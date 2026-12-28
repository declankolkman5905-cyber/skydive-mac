import Foundation

extension HoloEngine {
    static func buildSuit(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let thrusters = s.has("iron") || s.hasAny(["thruster", "thrusters", "flight", "jet", "jets", "rocket"])
        dr.begin("Boots", "Mag-lock boots")
        dr.setAnchor(HoloPoint(w * 0.15, h * 0.03, d * 0.4))
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * w * 0.15, y: 0, z: d * 0.04, width: w * 0.2, height: h * 0.06, depth: d * 0.9))
            dr.line(HoloPoint(sx * w * 0.06, h * 0.03, d * 0.49), HoloPoint(sx * w * 0.24, h * 0.03, d * 0.49), .accent)
        }
        dr.end()
        dr.begin("Legs", "Articulated greaves")
        dr.setAnchor(HoloPoint(w * 0.15, h * 0.3, d / 2))
        for sx in [-1.0, 1.0] {
            let x = sx * w * 0.15
            dr.add(HoloShape.box(x: x, y: h * 0.06, z: 0, width: w * 0.16, height: h * 0.2, depth: d * 0.58))
            dr.add(HoloShape.box(x: x, y: h * 0.26, z: 0, width: w * 0.18, height: h * 0.035, depth: d * 0.64, role: .accent))
            dr.add(HoloShape.box(x: x, y: h * 0.295, z: 0, width: w * 0.18, height: h * 0.2, depth: d * 0.64))
        }
        dr.end()
        dr.begin("Pelvis", "Armored belt")
        dr.setAnchor(HoloPoint(0, h * 0.52, d * 0.38))
        dr.add(HoloShape.box(x: 0, y: h * 0.495, z: 0, width: w * 0.5, height: h * 0.07, depth: d * 0.72))
        dr.line(HoloPoint(-w * 0.2, h * 0.55, d * 0.37), HoloPoint(w * 0.2, h * 0.55, d * 0.37), .accent)
        dr.end()
        dr.begin("Torso", "Chest and back plating")
        dr.setAnchor(HoloPoint(0, h * 0.7, d * 0.4))
        dr.add(HoloShape.box(x: 0, y: h * 0.565, z: 0, width: w * 0.56, height: h * 0.235, depth: d * 0.8))
        dr.add(HoloShape.box(x: 0, y: h * 0.80, z: 0, width: w * 0.16, height: h * 0.045, depth: d * 0.42, role: .secondary))
        dr.add(HoloShape.rectXY(x0: -w * 0.22, x1: w * 0.22, y0: h * 0.6, y1: h * 0.77, z: d * 0.41, role: .detail))
        dr.end()
        dr.begin("Chest core", "Arc reactor ring")
        let coreR = min(w * 0.09, h * 0.035)
        dr.setAnchor(HoloPoint(0, h * 0.705, d * 0.43))
        dr.add(HoloShape.ring(cx: 0, cy: h * 0.705, cz: d * 0.43, radius: coreR, segments: 16, front: true, role: .accent))
        dr.add(HoloShape.ring(cx: 0, cy: h * 0.705, cz: d * 0.43, radius: coreR * 0.55, segments: 12, front: true, role: .accent))
        for i in 0..<6 {
            let a = 2 * Double.pi * Double(i) / 6
            dr.line(HoloPoint(cos(a) * coreR * 0.58, h * 0.705 + sin(a) * coreR * 0.58, d * 0.43), HoloPoint(cos(a) * coreR, h * 0.705 + sin(a) * coreR, d * 0.43), .accent)
        }
        dr.end()
        dr.begin("Shoulders", "Pauldron plates")
        dr.setAnchor(HoloPoint(w * 0.38, h * 0.82, 0))
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * w * 0.36, y: h * 0.775, z: 0, width: w * 0.22, height: h * 0.075, depth: d * 0.86, role: .secondary))
        }
        dr.end()
        dr.begin("Gauntlets", "Arm and forearm armor")
        dr.setAnchor(HoloPoint(w * 0.44, h * 0.5, d * 0.36))
        for sx in [-1.0, 1.0] {
            let x = sx * w * 0.43
            dr.add(HoloShape.box(x: x, y: h * 0.6, z: 0, width: w * 0.12, height: h * 0.18, depth: d * 0.52))
            dr.add(HoloShape.box(x: x, y: h * 0.43, z: d * 0.03, width: w * 0.13, height: h * 0.17, depth: d * 0.58, role: .secondary))
            dr.add(HoloShape.box(x: x, y: h * 0.375, z: d * 0.03, width: w * 0.11, height: h * 0.055, depth: d * 0.44, role: .accent))
            dr.line(HoloPoint(x - w * 0.05, h * 0.51, d * 0.33), HoloPoint(x + w * 0.05, h * 0.51, d * 0.33), .accent)
        }
        dr.end()
        dr.begin("Helmet", "Faceplate and visor")
        dr.setAnchor(HoloPoint(0, h * 0.9, d * 0.42))
        dr.add(HoloShape.box(x: 0, y: h * 0.855, z: d * 0.02, width: w * 0.3, height: h * 0.095, depth: d * 0.72))
        dr.add(HoloShape.box(x: 0, y: h * 0.875, z: d * 0.385, width: w * 0.22, height: h * 0.058, depth: 1.6, role: .secondary))
        dr.line(HoloPoint(-w * 0.1, h * 0.915, d * 0.41), HoloPoint(w * 0.1, h * 0.915, d * 0.41), .accent)
        dr.end()
        if thrusters {
            dr.begin("Thrusters", "Back flight units")
            dr.setAnchor(HoloPoint(w * 0.2, h * 0.66, -d * 0.44))
            for sx in [-1.0, 1.0] {
                dr.add(HoloShape.box(x: sx * w * 0.2, y: h * 0.64, z: -d * 0.44, width: w * 0.12, height: h * 0.14, depth: d * 0.1, role: .accent))
            }
            dr.end()
            feats.append("Flight thrusters")
        }
        feats.append("Arc reactor")
        feats.append("Armor plating")
    }

    static func buildRobot(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let rover = s.hasAny(["rover", "wheels", "wheel", "tracks", "track"])
        dr.begin("Feet", rover ? "All-terrain wheels" : "Stabilizer feet")
        dr.setAnchor(HoloPoint(w * 0.16, h * 0.03, d * 0.35))
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * w * 0.16, y: 0, z: 0, width: w * 0.26, height: h * 0.05, depth: d * 0.72, role: .secondary))
        }
        dr.end()
        dr.begin("Legs", rover ? "Track pods" : "Actuator legs")
        dr.setAnchor(HoloPoint(w * 0.16, h * 0.25, d * 0.3))
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * w * 0.16, y: h * 0.05, z: 0, width: w * 0.2, height: h * 0.35, depth: d * 0.45))
            dr.add(HoloShape.box(x: sx * w * 0.16, y: h * 0.22, z: d * 0.23, width: w * 0.22, height: h * 0.04, depth: 1.2, role: .accent))
        }
        dr.end()
        dr.begin("Torso", "Processor chassis")
        dr.setAnchor(HoloPoint(0, h * 0.56, d * 0.34))
        dr.add(HoloShape.box(x: 0, y: h * 0.42, z: 0, width: w * 0.58, height: h * 0.28, depth: d * 0.66))
        dr.add(HoloShape.box(x: 0, y: h * 0.70, z: 0, width: w * 0.18, height: h * 0.04, depth: d * 0.36, role: .secondary))
        dr.end()
        dr.begin("Core", "Sensor core")
        let coreR = min(w * 0.1, h * 0.04)
        dr.setAnchor(HoloPoint(0, h * 0.56, d * 0.36))
        dr.add(HoloShape.ring(cx: 0, cy: h * 0.56, cz: d * 0.345, radius: coreR, segments: 14, front: true, role: .accent))
        dr.add(HoloShape.ring(cx: 0, cy: h * 0.56, cz: d * 0.345, radius: coreR * 0.45, segments: 8, front: true, role: .accent))
        dr.end()
        dr.begin("Arms", "Tool arms")
        dr.setAnchor(HoloPoint(w * 0.43, h * 0.56, d * 0.25))
        for sx in [-1.0, 1.0] {
            let x = sx * w * 0.42
            dr.add(HoloShape.box(x: x, y: h * 0.46, z: 0, width: w * 0.13, height: h * 0.25, depth: d * 0.34))
            dr.add(HoloShape.box(x: x, y: h * 0.40, z: d * 0.02, width: w * 0.15, height: h * 0.06, depth: d * 0.4, role: .secondary))
        }
        dr.end()
        dr.begin("Head", "Sensor head")
        dr.setAnchor(HoloPoint(0, h * 0.82, d * 0.34))
        dr.add(HoloShape.box(x: 0, y: h * 0.74, z: 0, width: w * 0.36, height: h * 0.13, depth: d * 0.5))
        dr.line(HoloPoint(-w * 0.13, h * 0.815, d * 0.26), HoloPoint(w * 0.13, h * 0.815, d * 0.26), .accent)
        dr.line(HoloPoint(0, h * 0.87, 0), HoloPoint(0, h * 0.985, 0), .secondary)
        dr.add(HoloShape.ring(cx: 0, cy: h * 0.985, cz: 0, radius: min(2, w * 0.04), segments: 8, role: .accent))
        dr.end()
        feats.append(rover ? "All-terrain wheels" : "Actuator legs")
        feats.append("Sensor core")
        feats.append("Tool arms")
    }

    static func buildDrone(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let bodyW = w * 0.32, bodyH = h * 0.4, bodyD = d * 0.42
        let bodyY = h * 0.25
        dr.begin("Body", "Carbon frame")
        dr.setAnchor(HoloPoint(0, bodyY + bodyH, 0))
        dr.add(HoloShape.box(x: 0, y: bodyY, z: 0, width: bodyW, height: bodyH, depth: bodyD))
        dr.add(HoloShape.rectXZ(x0: -bodyW * 0.36, x1: bodyW * 0.36, z0: -bodyD * 0.36, z1: bodyD * 0.36, y: bodyY + bodyH + 0.05, role: .accent))
        dr.end()
        dr.begin("Arms", "Four arms")
        dr.setAnchor(HoloPoint(w * 0.22, bodyY + bodyH, d * 0.22))
        for sz in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: 0, y: bodyY + bodyH * 0.3, z: sz * d * 0.2, width: w * 0.74, height: h * 0.05, depth: d * 0.05, role: .secondary))
        }
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * w * 0.2, y: bodyY + bodyH * 0.3, z: 0, width: w * 0.05, height: h * 0.05, depth: d * 0.74, role: .secondary))
        }
        dr.end()
        dr.begin("Rotors", "Four brushless rotors")
        let rr = min(min(w, d) * 0.1, h * 0.22)
        let ry = bodyY + bodyH * 0.36
        dr.setAnchor(HoloPoint(w * 0.38, ry, d * 0.38))
        for sx in [-1.0, 1.0] {
            for sz in [-1.0, 1.0] {
                let cx = sx * w * 0.38, cz = sz * d * 0.38
                dr.add(HoloShape.ring(cx: cx, cy: ry, cz: cz, radius: rr, segments: 16, role: .accent))
                dr.add(HoloShape.box(x: cx, y: ry - h * 0.02, z: cz, width: rr * 0.4, height: h * 0.04, depth: rr * 0.4, role: .secondary))
            }
        }
        dr.end()
        dr.begin("Skids", "Landing skids")
        dr.setAnchor(HoloPoint(w * 0.16, h * 0.02, d * 0.25))
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * w * 0.16, y: 0, z: 0, width: w * 0.05, height: h * 0.05, depth: d * 0.5, role: .secondary))
            dr.add(HoloShape.box(x: sx * w * 0.16, y: h * 0.05, z: 0, width: w * 0.05, height: max(1, bodyY - h * 0.05), depth: d * 0.05, role: .secondary))
        }
        dr.end()
        dr.begin("Camera", "Gimbal camera")
        let cw = w * 0.13, chh = h * 0.13
        dr.setAnchor(HoloPoint(0, bodyY - chh * 0.5, d * 0.12))
        dr.add(HoloShape.box(x: 0, y: max(1, bodyY - chh), z: d * 0.12, width: cw, height: chh, depth: d * 0.12, role: .accent))
        dr.add(HoloShape.ring(cx: 0, cy: max(1, bodyY - chh) + chh / 2, cz: d * 0.12 + d * 0.06 + 0.2, radius: min(cw, chh) * 0.3, segments: 10, front: true, role: .accent))
        dr.end()
        feats.append("4 brushless rotors")
        feats.append("Gimbal camera")
        feats.append("Landing skids")
    }

    static func buildLamp(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let r = min(w, d) * 0.46
        let baseH = max(1.5, h * 0.04)
        let stemH = max(2, h * 0.56)
        dr.begin("Base", "Weighted foot")
        dr.setAnchor(HoloPoint(0, baseH, r))
        dr.add(HoloShape.cylinder(cx: 0, bottomY: 0, cz: 0, radius: r * 0.72, height: baseH, segments: 16))
        dr.end()
        dr.begin("Stem", "Brass column")
        dr.setAnchor(HoloPoint(0, baseH + stemH * 0.5, r * 0.16))
        dr.add(HoloShape.cylinder(cx: 0, bottomY: baseH, cz: 0, radius: max(0.8, r * 0.12), height: stemH, segments: 10, role: .secondary))
        dr.end()
        dr.begin("Shade", "Tapered shade")
        let shadeY = baseH + stemH
        let shadeH = max(2, h - shadeY)
        dr.setAnchor(HoloPoint(0, h, r * 0.55))
        dr.add(HoloShape.cone(cx: 0, bottomY: shadeY, cz: 0, bottomRadius: r, topRadius: r * 0.34, height: shadeH, segments: 12))
        dr.add(HoloShape.ring(cx: 0, cy: shadeY, cz: 0, radius: r, segments: 16, role: .detail))
        dr.end()
        dr.begin("Bulb", "Warm emitter")
        dr.setAnchor(HoloPoint(0, shadeY + 2, 0))
        dr.add(HoloShape.ring(cx: 0, cy: min(h - 1, shadeY + 2), cz: 0, radius: r * 0.16, segments: 10, role: .accent))
        dr.end()
        feats.append("Tapered shade")
        feats.append("Warm emitter")
    }

    static func buildStand(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let baseH = max(1.5, h * 0.04)
        let colH = h * 0.5
        let cradleH = max(1.5, h * 0.05)
        let hasDevice = s.hasAny(["phone", "tablet", "screen", "device"])
        let deviceH = hasDevice ? h * 0.36 : 0
        dr.begin("Base", "Weighted base")
        dr.setAnchor(HoloPoint(0, baseH, d / 2))
        dr.add(HoloShape.box(x: 0, y: 0, z: 0, width: w, height: baseH, depth: d))
        dr.end()
        dr.begin("Arm", "Adjustable column")
        dr.setAnchor(HoloPoint(0, baseH + colH * 0.5, d / 2))
        dr.add(HoloShape.box(x: 0, y: baseH, z: 0, width: max(3, w * 0.2), height: colH, depth: max(2, d * 0.28), role: .secondary))
        dr.end()
        let cradleY = baseH + colH
        dr.begin("Cradle", "Device cradle")
        dr.setAnchor(HoloPoint(w * 0.36, cradleY + cradleH / 2, d / 2))
        dr.add(HoloShape.box(x: 0, y: cradleY, z: 0, width: w * 0.82, height: cradleH, depth: d * 0.8))
        dr.end()
        if hasDevice && deviceH > 2 {
            let topY = min(h - 1, cradleY + cradleH + deviceH)
            let deviceY = cradleY + cradleH
            let deviceHReal = max(2, topY - deviceY)
            let deviceD = max(1.2, d * 0.07)
            dr.begin("Device", "Display panel")
            dr.setAnchor(HoloPoint(0, deviceY + deviceHReal / 2, deviceD))
            dr.add(HoloShape.box(x: 0, y: deviceY, z: 0, width: w * 0.62, height: deviceHReal, depth: deviceD))
            dr.add(HoloShape.rectXY(x0: -w * 0.25, x1: w * 0.25, y0: deviceY + max(1, deviceHReal * 0.15), y1: topY - max(1, deviceHReal * 0.15), z: deviceD / 2 + 0.1, role: .accent))
            dr.end()
            feats.append("Display cradle")
        }
        feats.append("Weighted base")
        feats.append("Adjustable column")
    }

    static func buildBox(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String], minimal: Bool = false) {
        let w = s.w, d = s.d, h = s.h
        let speaker = s.has("speaker") || s.has("speakers")
        let legs = s.hasAny(["leg", "legs"]) && !minimal
        let wheels = s.hasAny(["wheel", "wheels", "caster", "casters", "rolling"]) && !minimal
        let drawersWanted = s.hasAny(["drawer", "drawers", "dresser"]) && !speaker && !minimal
        let drawerCount = drawersWanted ? s.count(["drawer", "drawers", "dresser"], 2 + Int(s.seed % 2)) : 0
        let shelves = (s.hasAny(["shelf", "shelves", "organizer", "divider", "dividers", "compartment", "compartment", "tray"]) || s.has("open")) && !minimal
        let screen = s.hasAny(["screen", "display", "monitor", "tv", "phone", "tablet", "computer", "pc"]) && !minimal && !speaker
        let led = s.hasAny(["led", "light", "glow", "lamp"]) && !minimal
        let handle = s.has("handle") && !minimal
        let cup = s.hasAny(["cup", "mug", "drink"]) && !minimal
        let glass = s.has("glass") && !minimal
        let ribs = s.hasAny(["rib", "ribs", "suitcase", "crate", "case", "backpack"]) && !minimal
        let vents = s.hasAny(["vent", "vents", "cooling", "airflow"]) && !minimal
        let wheelH = wheels ? min(4, h * 0.08) : 0
        let legH = legs ? min(max(h * 0.18, 4), 30) : 0
        let baseY = max(wheelH, legH)
        let bodyH = max(3, h - baseY)
        let legT = min(max(min(w, d) * 0.06, 2), 5)
        if legs || wheels {
            dr.begin("Legs", wheels ? "Locking casters" : "Support legs")
            dr.setAnchor(HoloPoint(w / 2 - legT, baseY, d / 2 - legT))
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    let cx = sx * (w / 2 - legT * 1.6), cz = sz * (d / 2 - legT * 1.6)
                    if legs { dr.add(HoloShape.box(x: cx, y: wheelH, z: cz, width: legT, height: max(1, legH - wheelH), depth: legT, role: .secondary)) }
                    if wheels { dr.add(HoloShape.box(x: cx, y: 0, z: cz, width: legT * 1.5, height: max(1, wheelH), depth: legT * 1.6, role: .secondary)) }
                }
            }
            dr.end()
            if wheels { feats.append("Locking casters") } else { feats.append("Support legs") }
        }
        dr.begin("Shell", "\(HoloFormat.cm(w)) x \(HoloFormat.cm(bodyH)) body")
        dr.setAnchor(HoloPoint(0, baseY + bodyH * 0.55, d / 2))
        dr.add(HoloShape.box(x: 0, y: baseY, z: 0, width: w, height: bodyH, depth: d))
        dr.end()
        let frontZ = d / 2 + 0.7
        var detailed = false
        if drawersWanted && drawerCount > 0 {
            dr.begin("Drawers", "\(drawerCount) drawer fronts")
            dr.setAnchor(HoloPoint(0, baseY + bodyH * 0.65, frontZ))
            let rowH = (bodyH - 4) / Double(drawerCount)
            for i in 0..<drawerCount {
                let fy = baseY + 2 + Double(i) * rowH + 0.9
                let fh = max(1.4, rowH - 1.8)
                dr.add(HoloShape.box(x: 0, y: fy, z: frontZ, width: w * 0.86, height: fh, depth: 1.2, role: .detail))
                dr.line(HoloPoint(-w * 0.12, fy + fh * 0.5, frontZ + 0.8), HoloPoint(w * 0.12, fy + fh * 0.5, frontZ + 0.8), .accent)
            }
            dr.end()
            feats.append("Drawers x\(drawerCount)")
            detailed = true
        }
        if shelves {
            let count = max(2, s.count(["shelf", "shelves", "tier", "tiers", "divider", "dividers"], 3))
            dr.begin("Shelves", "\(count) compartments")
            dr.setAnchor(HoloPoint(0, baseY + bodyH * 0.5, frontZ))
            for i in 1..<count {
                let y = baseY + bodyH * Double(i) / Double(count)
                dr.add(HoloShape.box(x: 0, y: y, z: 0, width: max(2, w * 0.9), height: 1.6, depth: max(2, d * 0.86), role: .secondary))
            }
            dr.end()
            feats.append("Divided storage")
            detailed = true
        }
        if screen {
            let sy = baseY + bodyH * 0.56
            dr.begin("Display", "Inset screen")
            dr.setAnchor(HoloPoint(0, sy + bodyH * 0.14, frontZ))
            dr.add(HoloShape.box(x: 0, y: sy, z: frontZ, width: w * 0.54, height: bodyH * 0.3, depth: 1.0, role: .accent))
            dr.end()
            feats.append("Inset screen")
            detailed = true
        }
        if speaker {
            dr.begin("Drivers", "Dual speaker cones")
            dr.setAnchor(HoloPoint(w * 0.2, baseY + bodyH * 0.5, frontZ + 0.2))
            let sr = min(w * 0.17, bodyH * 0.22)
            for sx in [-1.0, 1.0] {
                dr.add(HoloShape.ring(cx: sx * w * 0.2, cy: baseY + bodyH * 0.48, cz: frontZ + 0.2, radius: sr, segments: 16, front: true, role: .accent))
                dr.add(HoloShape.ring(cx: sx * w * 0.2, cy: baseY + bodyH * 0.48, cz: frontZ + 0.2, radius: sr * 0.36, segments: 10, front: true, role: .accent))
            }
            dr.add(HoloShape.ring(cx: 0, cy: baseY + bodyH * 0.82, cz: frontZ + 0.2, radius: sr * 0.3, segments: 10, front: true, role: .detail))
            dr.end()
            feats.append("Dual drivers")
            detailed = true
        }
        if led {
            dr.begin("Light bar", "Front glow strip")
            dr.setAnchor(HoloPoint(0, baseY + bodyH - 3, frontZ - 1))
            dr.add(HoloShape.box(x: 0, y: baseY + bodyH - 3.2, z: d / 2 - 1.5, width: w * 0.78, height: 1.0, depth: 1.0, role: .accent))
            dr.end()
            feats.append("Light bar")
            detailed = true
        }
        if handle {
            dr.begin("Handle", "Carry grip")
            let hy = baseY + bodyH * 0.82
            let hw = w * 0.13
            dr.setAnchor(HoloPoint(0, hy + 2, frontZ + 2))
            dr.line(HoloPoint(-hw, hy, frontZ), HoloPoint(-hw, hy + 4, frontZ), .detail)
            dr.line(HoloPoint(-hw, hy + 4, frontZ), HoloPoint(hw, hy + 4, frontZ), .detail)
            dr.line(HoloPoint(hw, hy + 4, frontZ), HoloPoint(hw, hy, frontZ), .detail)
            dr.end()
            feats.append("Carry handle")
            detailed = true
        }
        if ribs {
            dr.begin("Ribs", "Shell reinforcement")
            dr.setAnchor(HoloPoint(w * 0.28, baseY + bodyH * 0.5, frontZ))
            for fx in [-0.28, 0.28] {
                let x = w * fx
                dr.line(HoloPoint(x, baseY + 2, d / 2 + 0.2), HoloPoint(x, baseY + bodyH - 2, d / 2 + 0.2), .detail)
            }
            dr.end()
            feats.append("Rib reinforcement")
            detailed = true
        }
        if vents {
            dr.begin("Vents", "Cooling slots")
            dr.setAnchor(HoloPoint(0, baseY + bodyH * 0.22, frontZ))
            for i in 0..<3 {
                let y = baseY + bodyH * 0.16 + Double(i) * bodyH * 0.05
                dr.line(HoloPoint(-w * 0.24, y, d / 2 + 0.2), HoloPoint(w * 0.24, y, d / 2 + 0.2), .detail)
            }
            dr.end()
            feats.append("Cooling vents")
            detailed = true
        }
        if glass {
            dr.begin("Glass panel", "Smoked inset")
            dr.setAnchor(HoloPoint(0, baseY + bodyH * 0.55, frontZ))
            dr.add(HoloShape.box(x: 0, y: baseY + bodyH * 0.36, z: frontZ, width: w * 0.64, height: bodyH * 0.4, depth: 0.8, role: .detail))
            dr.end()
            feats.append("Glass panel")
            detailed = true
        }
        if cup {
            dr.begin("Cup holder", "Ring mount")
            dr.setAnchor(HoloPoint(w * 0.24, h, d * 0.16))
            dr.add(HoloShape.ring(cx: w * 0.24, cy: h, cz: d * 0.16, radius: min(4, min(w, d) * 0.1), segments: 14, role: .accent))
            dr.end()
            feats.append("Cup holder")
            detailed = true
        }
        if !detailed && !minimal {
            dr.begin("Accent frame", "Inset panel")
            dr.setAnchor(HoloPoint(0, baseY + bodyH * 0.5, frontZ))
            dr.add(HoloShape.rectXY(x0: -w * 0.34, x1: w * 0.34, y0: baseY + bodyH * 0.25, y1: baseY + bodyH * 0.75, z: d / 2 + 0.2, role: .accent))
            dr.end()
            feats.append("Inset panel")
        }
    }
}
