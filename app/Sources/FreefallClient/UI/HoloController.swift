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

    private init() {}

    var isShowing: Bool { panel != nil }

    /// Called from the session when the user asks to build or design something.
    func handleRequest(_ text: String) {
        if Thread.isMainThread {
            handleRequestOnMain(text)
        } else {
            DispatchQueue.main.async { [weak self] in self?.handleRequestOnMain(text) }
        }
    }

    /// Called when the session stops (Esc or STOP).
    func dismiss() {
        if Thread.isMainThread {
            dismissOnMain()
        } else {
            DispatchQueue.main.async { [weak self] in self?.dismissOnMain() }
        }
    }

    private func handleRequestOnMain(_ text: String) {
        guard HoloIntent.isDesignRequest(text) else { return }
        show(HoloEngine.make(from: text))
    }

    private func show(_ blueprint: HoloBlueprint) {
        teardown()
        guard let screen = targetScreen() else { return }
        let reduce = Theme.Motion.reduce
        let startedAt = Date()
        let panel = HoloPanel(
            contentRect: screen.frame,
            styleMask: [.borderless, .nonactivatingPanel],
            backing: .buffered,
            defer: false
        )
        panel.level = NSWindow.Level(rawValue: NSWindow.Level.screenSaver.rawValue - 1)
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = false
        panel.ignoresMouseEvents = true
        panel.isReleasedWhenClosed = false
        panel.hidesOnDeactivate = false
        panel.collectionBehavior = [.canJoinAllSpaces, .stationary, .fullScreenAuxiliary, .ignoresCycle]
        panel.sharingType = .none
        panel.animationBehavior = .none
        panel.isMovable = false
        let host = NSHostingView(
            rootView: HoloBlueprintView(blueprint: blueprint, startedAt: startedAt, reduceMotion: reduce)
        )
        host.frame = NSRect(origin: .zero, size: screen.frame.size)
        host.autoresizingMask = [.width, .height]
        panel.contentView = host
        panel.setFrame(screen.frame, display: false)
        panel.orderFrontRegardless()
        self.panel = panel
        installEscapeMonitors()
        observeScreens()
        let duration = reduce ? HoloTimeline.readyStart + 3.0 : HoloTimeline.total
        let work = DispatchWorkItem { [weak self] in self?.dismissOnMain() }
        autoClose = work
        DispatchQueue.main.asyncAfter(deadline: .now() + duration, execute: work)
    }

    private func targetScreen() -> NSScreen? {
        let mouse = NSEvent.mouseLocation
        if let hit = NSScreen.screens.first(where: { NSMouseInRect(mouse, $0.frame, false) }) {
            return hit
        }
        return NSScreen.main ?? NSScreen.screens.first
    }

    private func installEscapeMonitors() {
        guard globalEsc == nil, localEsc == nil else { return }
        globalEsc = NSEvent.addGlobalMonitorForEvents(matching: [.keyDown]) { [weak self] event in
            guard event.keyCode == 53 else { return }
            self?.escapeSeen()
        }
        localEsc = NSEvent.addLocalMonitorForEvents(matching: [.keyDown]) { [weak self] event in
            if event.keyCode == 53 { self?.escapeSeen() }
            return event
        }
    }

    private func escapeSeen() {
        if Thread.isMainThread {
            registerEscape()
        } else {
            DispatchQueue.main.async { [weak self] in self?.registerEscape() }
        }
    }

    private func registerEscape() {
        guard panel != nil else { return }
        let now = ProcessInfo.processInfo.systemUptime
        if now - lastEscape > 1.5 { escapeCount = 0 }
        lastEscape = now
        escapeCount += 1
        if escapeCount >= 2 {
            escapeCount = 0
            dismissOnMain()
        }
    }

    private func observeScreens() {
        guard screenToken == nil else { return }
        screenToken = NotificationCenter.default.addObserver(
            forName: NSApplication.didChangeScreenParametersNotification,
            object: nil,
            queue: .main
        ) { [weak self] _ in
            guard let self, let panel = self.panel, let screen = self.targetScreen() else { return }
            panel.setFrame(screen.frame, display: true)
        }
    }

    private func dismissOnMain() {
        teardown()
    }

    private func teardown() {
        autoClose?.cancel()
        autoClose = nil
        if let monitor = globalEsc {
            NSEvent.removeMonitor(monitor)
            globalEsc = nil
        }
        if let monitor = localEsc {
            NSEvent.removeMonitor(monitor)
            localEsc = nil
        }
        if let token = screenToken {
            NotificationCenter.default.removeObserver(token)
            screenToken = nil
        }
        if let panel {
            panel.orderOut(nil)
            panel.contentView = nil
            self.panel = nil
        }
        escapeCount = 0
        lastEscape = 0
    }
}
