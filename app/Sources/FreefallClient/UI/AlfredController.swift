import AppKit
import Combine
import FreefallCore
import SwiftUI

/// Pure geometry helper for Alfred's badge and inward answer card panels.
/// Uses AppKit coordinates (origin at bottom-left of the screen's `visibleFrame`).
public enum AlfredLayout {
    public static let badgeSize: CGFloat = 128
    public static let edgeMargin: CGFloat = 12
    public static let cardSize = CGSize(width: 420, height: 180)
    public static let cardGap: CGFloat = 10
    public static let verticalFraction: CGFloat = 0.62

    public static func badgeFrame(side: AlfredModel.Side, in visibleFrame: CGRect) -> CGRect {
        let width = min(badgeSize, visibleFrame.width)
        let height = min(badgeSize, visibleFrame.height)
        let rawX: CGFloat
        switch side {
        case .right:
            rawX = visibleFrame.maxX - edgeMargin - width
        case .left:
            rawX = visibleFrame.minX + edgeMargin
        }
        let rawY = visibleFrame.maxY - visibleFrame.height * verticalFraction - height / 2
        return clamp(CGRect(x: rawX, y: rawY, width: width, height: height), to: visibleFrame)
    }

    public static func cardFrame(side: AlfredModel.Side, badgeFrame badge: CGRect, in visibleFrame: CGRect) -> CGRect {
        let width = min(cardSize.width, max(120, visibleFrame.width - edgeMargin * 2))
        let height = min(cardSize.height, max(80, visibleFrame.height - edgeMargin * 2))
        let rawX: CGFloat
        switch side {
        case .right:
            rawX = badge.minX - cardGap - width
        case .left:
            rawX = badge.maxX + cardGap
        }
        let rawY = badge.midY - height / 2
        return clamp(CGRect(x: rawX, y: rawY, width: width, height: height), to: visibleFrame)
    }

    static func clamp(_ rect: CGRect, to bounds: CGRect) -> CGRect {
        let maxX = max(bounds.minX, bounds.maxX - rect.width)
        let maxY = max(bounds.minY, bounds.maxY - rect.height)
        let x = min(max(rect.minX, bounds.minX), maxX)
        let y = min(max(rect.minY, bounds.minY), maxY)
        return CGRect(x: x, y: y, width: rect.width, height: rect.height)
    }
}

/// Borderless, click-through, non-activating floating panel excluded from capture.
final class AlfredPanel: NSPanel {
    init(frame: CGRect) {
        super.init(contentRect: frame, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        level = .floating
        isOpaque = false
        backgroundColor = .clear
        hasShadow = false
        ignoresMouseEvents = true
        isReleasedWhenClosed = false
        hidesOnDeactivate = false
        collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]
        sharingType = .none
        OwnWindows.set(windowNumber, ignoresMouseEvents: true)
    }

    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
}

/// Manages Alfred's badge panel, inward answer card panel, and 15 Hz animation tick.
public final class AlfredController {
    public let model: AlfredModel

    private var badgePanel: AlfredPanel?
    private var cardPanel: AlfredPanel?
    private var timer: Timer?
    private var screenObserver: NSObjectProtocol?
    private var answerObserver: AnyCancellable?
    private var didPlayLaunchReveal = false

    public init(model: AlfredModel = AlfredModel()) {
        self.model = model
    }

    deinit {
        hide()
    }

    public func apply(settings: CompanionSettings) {
        model.side = AlfredModel.Side(rawSetting: settings.alfredSide)
        model.sipInterval = TimeInterval(settings.alfredSipMinutes * 60)
        if settings.alfredEnabled {
            show()
            reposition()
        } else {
            hide()
        }
    }

    public func show() {
        model.visible = true
        if !didPlayLaunchReveal {
            didPlayLaunchReveal = true
            model.beginReveal()
        }
        if badgePanel == nil {
            let frame = currentBadgeFrame()
            let panel = AlfredPanel(frame: frame)
            panel.contentView = NSHostingView(rootView: AlfredHologramBadgeView(model: model))
            badgePanel = panel
        }
        if cardPanel == nil {
            let badge = badgePanel?.frame ?? currentBadgeFrame()
            let frame = currentCardFrame(badgeFrame: badge)
            let panel = AlfredPanel(frame: frame)
            panel.contentView = NSHostingView(rootView: AlfredCardView(model: model))
            cardPanel = panel
        }
        reposition()
        badgePanel?.orderFrontRegardless()
        updateCardVisibility(hasText: model.answerText != nil)
        startObservers()
        startTimer()
    }

    public func hide() {
        model.visible = false
        stopTimer()
        stopObservers()
        cardPanel?.orderOut(nil)
        badgePanel?.orderOut(nil)
    }

    public func speak(_ text: String) {
        guard model.visible else { return }
        model.speak(text)
        reposition()
        updateCardVisibility(hasText: model.answerText != nil)
    }

    public func previewSip() {
        guard model.visible else { return }
        model.requestSip(force: true)
        updateCardVisibility(hasText: false)
    }

    public func reposition() {
        guard let screen = NSScreen.main ?? NSScreen.screens.first else { return }
        let visible = screen.visibleFrame
        let badge = AlfredLayout.badgeFrame(side: model.side, in: visible)
        let card = AlfredLayout.cardFrame(side: model.side, badgeFrame: badge, in: visible)
        badgePanel?.setFrame(badge, display: true)
        cardPanel?.setFrame(card, display: true)
    }

    private func currentBadgeFrame() -> CGRect {
        guard let visible = (NSScreen.main ?? NSScreen.screens.first)?.visibleFrame else {
            return CGRect(x: 0, y: 0, width: AlfredLayout.badgeSize, height: AlfredLayout.badgeSize)
        }
        return AlfredLayout.badgeFrame(side: model.side, in: visible)
    }

    private func currentCardFrame(badgeFrame: CGRect) -> CGRect {
        guard let visible = (NSScreen.main ?? NSScreen.screens.first)?.visibleFrame else {
            return CGRect(origin: .zero, size: AlfredLayout.cardSize)
        }
        return AlfredLayout.cardFrame(side: model.side, badgeFrame: badgeFrame, in: visible)
    }

    private func updateCardVisibility(hasText: Bool) {
        if model.visible && hasText {
            cardPanel?.orderFrontRegardless()
        } else {
            cardPanel?.orderOut(nil)
        }
    }

    private func startTimer() {
        guard timer == nil else { return }
        timer = Timer.scheduledTimer(withTimeInterval: 1.0 / 15.0, repeats: true) { [weak self] _ in
            self?.model.tick()
        }
    }

    private func stopTimer() {
        timer?.invalidate()
        timer = nil
    }

    private func startObservers() {
        if screenObserver == nil {
            screenObserver = NotificationCenter.default.addObserver(
                forName: NSApplication.didChangeScreenParametersNotification,
                object: nil,
                queue: .main
            ) { [weak self] _ in
                self?.reposition()
            }
        }
        if answerObserver == nil {
            answerObserver = model.$answerText
                .receive(on: RunLoop.main)
                .sink { [weak self] text in
                    self?.updateCardVisibility(hasText: text != nil)
                }
        }
    }

    private func stopObservers() {
        if let obs = screenObserver {
            NotificationCenter.default.removeObserver(obs)
            screenObserver = nil
        }
        answerObserver = nil
    }
}
