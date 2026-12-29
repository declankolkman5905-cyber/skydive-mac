import Foundation
import CoreGraphics

enum HoloStage: Int {
    case link
    case scan
    case assemble
    case ready
    case release
}

struct HoloTimeline {
    static let link: Double = 0.7
    static let scan: Double = 3.1
    static let assemble: Double = 1.5
    static let ready: Double = 17.0
    static let release: Double = 1.2
    static var total: Double { link + scan + assemble + ready + release }

    static var scanStart: Double { link }
    static var assembleStart: Double { link + scan }
    static var readyStart: Double { link + scan + assemble }
    static var releaseStart: Double { link + scan + assemble + ready }

    struct Frame {
        var elapsed: Double
        var stage: HoloStage
        var stageProgress: Double
        var drawProgress: Double
        var scanPosition: Double
        var scanOpacity: Double
        var gridOpacity: Double
        var hudOpacity: Double
        var modelOpacity: Double
        var fade: Double
        var isFinished: Bool
        var calloutsVisible: Bool
        var partReveal: [Double]
        var typedFraction: Double
    }

    static func frame(elapsed: Double, reduceMotion: Bool = false, partCount: Int = 0) -> Frame {
        let t = min(max(0, elapsed), total)
        let finished = elapsed >= total
        let count = max(0, partCount)
        let stage: HoloStage
        let progress: Double
        if t < link {
            stage = .link
            progress = clamp(t / link)
        } else if t < assembleStart {
            stage = .scan
            progress = clamp((t - link) / scan)
        } else if t < readyStart {
            stage = .assemble
            progress = clamp((t - assembleStart) / assemble)
        } else if t < releaseStart {
            stage = .ready
            progress = clamp((t - readyStart) / ready)
        } else {
            stage = .release
            progress = clamp((t - releaseStart) / release)
        }

        let fade = stage == .release ? 1 - easeInOut(progress) : 1
        let gridOpacity = (stage == .link ? clamp(t / 0.45) : 1) * fade
        let hudOpacity = (stage == .link ? clamp(t / 0.42) : 1) * fade

        var scanPosition: Double = 0
        var scanOpacity: Double = 0
        if stage == .scan {
            scanPosition = reduceMotion ? 0.5 : 1 - progress
            scanOpacity = reduceMotion ? 0 : (min(1, progress * 8) * min(1, (1 - progress) * 6))
        }

        let drawProgress: Double
        switch stage {
        case .link, .scan:
            drawProgress = 0
        case .assemble:
            drawProgress = easeInOut(progress)
        case .ready, .release:
            drawProgress = 1
        }

        var modelOpacity = 0.0
        switch stage {
        case .link:
            modelOpacity = 0
        case .scan:
            modelOpacity = reduceMotion ? 0.55 : 0.32
        case .assemble:
            modelOpacity = 1
        case .ready:
            modelOpacity = 1
        case .release:
            modelOpacity = fade
        }

        var typedFraction = 0.0
        switch stage {
        case .link:
            typedFraction = 0
        case .scan:
            typedFraction = reduceMotion ? 1 : progress
        case .assemble, .ready, .release:
            typedFraction = 1
        }

        var reveal = [Double](repeating: 0, count: count)
        if count > 0 {
            switch stage {
            case .link, .scan:
                break
            case .assemble:
                let span = 0.62
                for i in 0..<count {
                    let start = Double(i) / Double(count) * span
                    let local = clamp((progress - start) / 0.38)
                    reveal[i] = easeOut(local)
                }
            case .ready, .release:
                reveal = [Double](repeating: 1, count: count)
            }
        }

        let calloutsVisible = stage == .ready || stage == .release || (stage == .assemble && progress > 0.86)

        return Frame(
            elapsed: t,
            stage: stage,
            stageProgress: progress,
            drawProgress: drawProgress,
            scanPosition: scanPosition,
            scanOpacity: scanOpacity,
            gridOpacity: gridOpacity,
            hudOpacity: hudOpacity,
            modelOpacity: modelOpacity,
            fade: fade,
            isFinished: finished,
            calloutsVisible: calloutsVisible,
            partReveal: reveal,
            typedFraction: typedFraction
        )
    }

    static func typed(_ full: String, fraction: Double) -> String {
        let clamped = clamp(fraction)
        let n = Int((Double(full.count) * clamped).rounded(.down))
        if n <= 0 { return "" }
        if n >= full.count { return full }
        return String(full.prefix(n))
    }

    static func clamp(_ x: Double) -> Double {
        min(1, max(0, x))
    }

    static func easeOut(_ x: Double) -> Double {
        let c = clamp(x)
        return 1 - pow(1 - c, 3)
    }

    static func easeInOut(_ x: Double) -> Double {
        let c = clamp(x)
        if c < 0.5 { return 4 * c * c * c }
        return 1 - pow(-2 * c + 2, 3) / 2
    }
}

struct HoloProjected {
    var point: CGPoint
    var depth: Double
}

enum HoloProjection {
    static func project(
        _ p: HoloPoint,
        pivot: HoloPoint = HoloPoint(x: 0, y: 0, z: 0),
        yaw: Double,
        pitch: Double,
        scale: Double,
        center: CGPoint,
        perspective: Double = 0
    ) -> HoloProjected {
        let x0 = p.x - pivot.x
        let y0 = p.y - pivot.y
        let z0 = p.z - pivot.z
        let cy = cos(yaw)
        let sy = sin(yaw)
        let x1 = x0 * cy + z0 * sy
        let z1 = -x0 * sy + z0 * cy
        let cp = cos(pitch)
        let sp = sin(pitch)
        let y2 = y0 * cp - z1 * sp
        let z2 = y0 * sp + z1 * cp
        var factor = 1.0
        if perspective > 0 {
            let camera = 1 / perspective
            let denom = max(0.2, camera - z2)
            factor = camera / denom
        }
        let sx = center.x + CGFloat(x1 * factor) * CGFloat(scale)
        let sy2 = center.y - CGFloat(y2 * factor) * CGFloat(scale)
        return HoloProjected(point: CGPoint(x: sx, y: sy2), depth: z2)
    }
}
