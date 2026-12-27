import AppKit
import Foundation
import SwiftUI

// Full-screen, click-through builder hologram. The panel never becomes key or
// main, never captures the mouse and is hidden from screen capture. It is
// driven by local geometry (HoloEngine), so it needs no network or keys.

final class HoloPanel: NSPanel {
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
}

final class HoloController {
    static let shared = HoloController()

    private var panel: HoloPanel?
    private var autoClose: DispatchWorkItem?
    private var globalEsc: Any?
    private var localEsc: Any?
    private var screenToken: NSObjectProtocol?
    private var escapeCount = 0
    private var lastEscape: TimeInterval = 0
    private var lastActivity = ""
    private var lastShownActivity = ""

    private init() {}

    var isShowing: Bool { panel != nil }

    /// Called when the user sends text, speaks, or a live transcript arrives.
    /// Opens the hologram on demand for any subject, and for build/design asks.
    func handleRequest(_ text: String) {
        if Thread.isMainThread {
            handleRequestOnMain(text)
        } else {
            DispatchQueue.main.async { [weak self] in self?.handleRequestOnMain(text) }
        }
    }

    /// Called on assistant actions (commands, task titles, labels, speech).
    /// Shows what the app is doing when the text names a real activity.
    func noteActivity(_ text: String) {
        if Thread.isMainThread {
            noteActivityOnMain(text)
        } else {
            DispatchQueue.main.async { [weak self] in self?.noteActivityOnMain(text) }
        }
    }

    /// Called when the session stops (Esc twice or STOP).
    func dismiss() {
        if Thread.isMainThread {
            dismissOnMain()
        } else {
            DispatchQueue.main.async { [weak self] in self?.dismissOnMain() }
        }
    }

    private func handleRequestOnMain(_ text: String) {
        guard HoloIntent.isHologramRequest(text) || HoloIntent.isDesignRequest(text) else { return }
        if HoloIntent.isActivityQuery(text) {
            showOnMain(HoloEngine.makeActivity(from: lastActivity))
            return
        }
        let lower = text.lowercased()
        if lower.hasPrefix("open ") || lower.hasPrefix("launch ") {
            lastActivity = text
            showOnMain(HoloEngine.makeActivity(from: text))
            return
        }
        let subject = HoloIntent.holoSubject(from: text)
        if subject.isEmpty {
            showOnMain(HoloEngine.makeActivity(from: lastActivity))
            return
        }
        lastActivity = text
        if subject == text {
            showOnMain(HoloEngine.make(from: text))
        } else {
            showOnMain(HoloEngine.make(from: subject))
        }
    }

    private func noteActivityOnMain(_ text: String) {
        guard HoloIntent.isMeaningfulActivity(text) else { return }
        let clean = text.trimmingCharacters(in: .whitespacesAndNewlines)
        lastActivity = clean
        if isShowing && clean == lastShownActivity { return }
        lastShownActivity = clean
        showOnMain(HoloEngine.makeActivity(from: clean))
    }

    private func showOnMain(_ blueprint: HoloBlueprint) {
        dismissOnMain()
        lastShownActivity = blueprint.title
        guard let screen = NSScreen.main ?? NSScreen.screens.first else { return }
        let frame = screen.frame
        let p = HoloPanel(contentRect: frame, styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        p.isFloatingPanel = true
        p.becomesKeyOnlyIfNeeded = true
        p.hidesOnDeactivate = false
        p.isReleasedWhenClosed = false
        p.ignoresMouseEvents = true
        p.hasShadow = false
        p.isOpaque = false
        p.backgroundColor = .clear
        p.sharingType = .none
        p.collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .ignoresCycle, .stationary]
        p.level = NSWindow.Level(rawValue: NSWindow.Level.screenSaver.rawValue - 1)
        let host = NSHostingView(rootView: HoloBlueprintView(blueprint: blueprint))
        host.frame = NSRect(origin: .zero, size: frame.size)
        host.autoresizingMask = [.width, .height]
        p.contentView = host
        p.setFrame(frame, display: true)
        p.orderFrontRegardless()
        panel = p
        installEscapeMonitors()
        observeScreens()
        let reduced = Theme.Motion.reduce
        let seconds = reduced ? 3.0 : HoloTimeline.total
        let work = DispatchWorkItem { [weak self] in self?.dismissOnMain() }
        autoClose = work
        DispatchQueue.main.asyncAfter(deadline: .now() + seconds, execute: work)
    }

    private func dismissOnMain() {
        autoClose?.cancel()
        autoClose = nil
        if let g = globalEsc {
            NSEvent.removeMonitor(g)
            globalEsc = nil
        }
        if let l = localEsc {
            NSEvent.removeMonitor(l)
            localEsc = nil
        }
        if let token = screenToken {
            NotificationCenter.default.removeObserver(token)
            screenToken = nil
        }
        escapeCount = 0
        lastEscape = 0
        panel?.orderOut(nil)
        panel?.close()
        panel = nil
    }

    private func installEscapeMonitors() {
        if globalEsc == nil {
            globalEsc = NSEvent.addGlobalMonitorForEvents(matching: .keyDown) { [weak self] event in
                if event.keyCode == 53 { DispatchQueue.main.async { self?.handleEscape() } }
            }
        }
        if localEsc == nil {
            localEsc = NSEvent.addLocalMonitorForEvents(matching: .keyDown) { [weak self] event in
                if event.keyCode == 53 { self?.handleEscape() }
                return event
            }
        }
    }

    private func handleEscape() {
        let now = Date().timeIntervalSince1970
        if now - lastEscape > 1.5 { escapeCount = 0 }
        escapeCount += 1
        lastEscape = now
        if escapeCount >= 2 { dismissOnMain() }
    }

    private func observeScreens() {
        if let token = screenToken {
            NotificationCenter.default.removeObserver(token)
            screenToken = nil
        }
        screenToken = NotificationCenter.default.addObserver(forName: NSApplication.didChangeScreenParametersNotification, object: nil, queue: .main) { [weak self] _ in
            self?.dismissOnMain()
        }
    }
}
