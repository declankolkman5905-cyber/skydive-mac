import Foundation

extension HoloEngine {
    static func buildCabinet(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let wheels = s.hasAny(["wheel", "wheels", "caster", "casters", "rolling"])
        let legs = s.hasAny(["leg", "legs"]) && !wheels
        let baseH = wheels ? min(4, h * 0.06) : (legs ? min(max(h * 0.12, 5), 14) : min(max(h * 0.04, 2), 5))
        let bodyY = baseH
        let bodyH = max(4, h - baseH)
        let doors = s.hasAny(["door", "doors", "wardrobe", "closet", "cupboard"]) && !s.hasAny(["drawer", "drawers"])
        let open = s.hasAny(["open", "shelves", "shelving"]) && !doors && !s.hasAny(["drawer", "drawers"])
        let drawers = s.hasAny(["drawer", "drawers"]) ? s.count(["drawer", "drawers"], 3) : 2 + Int(s.seed % 3)
        dr.begin("Carcass", "\(HoloFormat.cm(w)) x \(HoloFormat.cm(h)) shell")
        dr.setAnchor(HoloPoint(0, bodyY + bodyH * 0.5, d / 2))
        dr.add(HoloShape.box(x: 0, y: bodyY, z: 0, width: w, height: bodyH, depth: d))
        dr.end()
        dr.begin("Base", wheels ? "Locking casters" : (legs ? "Tapered legs" : "Recessed plinth"))
        if wheels {
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: sx * (w / 2 - 6), y: 0, z: sz * (d / 2 - 5), width: 4, height: baseH, depth: 4.5, role: .secondary))
                }
            }
            feats.append("Locking casters")
        } else if legs {
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: sx * (w / 2 - 5), y: 0, z: sz * (d / 2 - 5), width: 4, height: baseH, depth: 4, role: .secondary))
                }
            }
            feats.append("Tapered legs")
        } else {
            dr.add(HoloShape.box(x: 0, y: 0, z: 0, width: w * 0.92, height: baseH, depth: d * 0.86, role: .secondary))
        }
        dr.end()
        if doors {
            dr.begin("Doors", "Two inset doors")
            dr.setAnchor(HoloPoint(w * 0.22, bodyY + bodyH * 0.55, d / 2 + 0.8))
            for sx in [-1.0, 1.0] {
                dr.add(HoloShape.box(x: sx * w * 0.23, y: bodyY + 2, z: d / 2 + 0.7, width: w * 0.44, height: bodyH - 4, depth: 1.2, role: .detail))
                dr.line(HoloPoint(sx * 2.5, bodyY + bodyH * 0.42, d / 2 + 1.5), HoloPoint(sx * 2.5, bodyY + bodyH * 0.58, d / 2 + 1.5), .accent)
            }
            dr.end()
            feats.append("Inset doors")
        } else if open {
            let count = max(2, s.count(["shelf", "shelves", "tier", "tiers"], 3))
            dr.begin("Open shelves", "\(count) display tiers")
            dr.setAnchor(HoloPoint(0, bodyY + bodyH * 0.5, d / 2))
            for i in 1..<count {
                let y = bodyY + bodyH * Double(i) / Double(count)
                dr.add(HoloShape.box(x: 0, y: y, z: 0, width: w * 0.92, height: 1.8, depth: d * 0.88, role: .secondary))
            }
            dr.add(HoloShape.rectXY(x0: -w * 0.42, x1: w * 0.42, y0: bodyY + 1.5, y1: bodyY + bodyH - 1.5, z: d / 2 + 0.45, role: .detail))
            dr.end()
            feats.append("Open shelving")
        } else {
            dr.begin("Drawers", "\(drawers) drawer fronts")
            dr.setAnchor(HoloPoint(0, bodyY + bodyH * 0.66, d / 2 + 0.8))
            let rowH = (bodyH - 4) / Double(drawers)
            for i in 0..<drawers {
                let fy = bodyY + 2 + Double(i) * rowH + 0.9
                let fh = max(1.5, rowH - 1.8)
                dr.add(HoloShape.box(x: 0, y: fy, z: d / 2 + 0.7, width: w * 0.88, height: fh, depth: 1.2, role: .detail))
                dr.line(HoloPoint(-w * 0.12, fy + fh * 0.5, d / 2 + 1.5), HoloPoint(w * 0.12, fy + fh * 0.5, d / 2 + 1.5), .accent)
            }
            dr.end()
            feats.append("Drawers x\(drawers)")
        }
    }

    static func buildBed(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let headT = min(max(d * 0.03, 4), 8)
        let legH = min(max(h * 0.1, 6), 14)
        let frameH = min(max(h * 0.18, 10), 26)
        let mattH = min(max(h * 0.2, 12), 28)
        let frameY = legH
        let mattY = frameY + frameH
        let bodyZ = headT / 2
        let bodyD = max(10, d - headT)
        let mattressD = max(8, bodyD - 8)
        dr.begin("Headboard", "\(HoloFormat.cm(h)) panel")
        dr.setAnchor(HoloPoint(0, h * 0.7, -d / 2 + headT))
        dr.add(HoloShape.box(x: 0, y: 0, z: -d / 2 + headT / 2, width: w, height: h, depth: headT))
        dr.add(HoloShape.rectXY(x0: -w * 0.38, x1: w * 0.38, y0: h * 0.48, y1: h * 0.86, z: -d / 2 + headT + 0.05, role: .detail))
        dr.end()
        dr.begin("Frame", "Slatted base")
        dr.setAnchor(HoloPoint(w / 2, frameY + frameH / 2, bodyZ))
        dr.add(HoloShape.box(x: 0, y: frameY, z: bodyZ, width: w, height: frameH, depth: bodyD))
        for sx in [-1.0, 1.0] {
            for sz in [-1.0, 1.0] {
                dr.add(HoloShape.box(x: sx * (w / 2 - 5), y: 0, z: bodyZ + sz * (bodyD / 2 - 6), width: 4, height: legH, depth: 4, role: .secondary))
            }
        }
        dr.end()
        dr.begin("Mattress", "Layered foam")
        dr.setAnchor(HoloPoint(0, mattY + mattH, bodyZ + mattressD / 2))
        dr.add(HoloShape.box(x: 0, y: mattY, z: bodyZ, width: max(10, w - 8), height: mattH, depth: mattressD, role: .secondary))
        dr.end()
        dr.begin("Pillows", "Two pillows")
        dr.setAnchor(HoloPoint(0, mattY + mattH + 6, bodyZ - mattressD * 0.3))
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * w * 0.19, y: mattY + mattH, z: bodyZ - mattressD * 0.3, width: w * 0.3, height: min(7, h * 0.08), depth: min(30, mattressD * 0.16), role: .accent))
        }
        dr.end()
        if s.hasAny(["blanket", "duvet", "cover", "quilt"]) {
            dr.begin("Blanket", "Folded throw")
            dr.setAnchor(HoloPoint(0, mattY + mattH + 1, bodyZ + mattressD * 0.2))
            dr.add(HoloShape.box(x: 0, y: mattY + mattH, z: bodyZ + mattressD * 0.16, width: max(8, w - 12), height: 1.8, depth: mattressD * 0.5, role: .detail))
            dr.end()
            feats.append("Folded blanket")
        }
        feats.append("Slatted base")
    }

    static func buildRoom(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let hw = w / 2, hd = d / 2
        dr.begin("Floor", "Grid + boundary")
        dr.setAnchor(HoloPoint(0, 0, hd))
        dr.add(HoloShape.rectXZ(x0: -hw, x1: hw, z0: -hd, z1: hd, y: 0, role: .primary))
        let cells = 8
        for i in 1..<cells {
            let x = -hw + w * Double(i) / Double(cells)
            dr.line(HoloPoint(x, 0, -hd), HoloPoint(x, 0, hd), .secondary)
            let z = -hd + d * Double(i) / Double(cells)
            dr.line(HoloPoint(-hw, 0, z), HoloPoint(hw, 0, z), .secondary)
        }
        dr.end()
        dr.begin("Walls", "Open corner shell")
        dr.setAnchor(HoloPoint(0, h * 0.6, -hd))
        dr.add(HoloShape.rectXY(x0: -hw, x1: hw, y0: 0, y1: h, z: -hd, role: .primary))
        dr.line(HoloPoint(-hw, 0, -hd), HoloPoint(-hw, 0, hd))
        dr.line(HoloPoint(-hw, 0, hd), HoloPoint(-hw, h, hd))
        dr.line(HoloPoint(-hw, h, hd), HoloPoint(-hw, h, -hd))
        dr.end()
        var placed = false
        if s.hasAny(["desk", "table", "workbench"]) {
            let dw = w * 0.34, dd = d * 0.2, topY = h * 0.28
            let cx = -hw + dw / 2 + w * 0.08, cz = -hd + dd / 2 + d * 0.16
            dr.begin("Desk", "Work zone")
            dr.setAnchor(HoloPoint(cx, topY + 3, cz + dd / 2))
            dr.add(HoloShape.box(x: cx, y: topY, z: cz, width: dw, height: 3, depth: dd))
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: cx + sx * (dw / 2 - 2), y: 0, z: cz + sz * (dd / 2 - 2), width: 2.5, height: topY, depth: 2.5, role: .secondary))
                }
            }
            dr.end()
            feats.append("Desk zone")
            placed = true
        }
        if s.hasAny(["bed", "couch", "sofa"]) {
            let bw = w * 0.4, bd = d * 0.34, bh = h * 0.16
            let cx = hw - bw / 2 - w * 0.08, cz = hd - bd / 2 - d * 0.08
            dr.begin("Bed", "Rest zone")
            dr.setAnchor(HoloPoint(cx, bh, cz + bd / 2))
            dr.add(HoloShape.box(x: cx, y: 0, z: cz, width: bw, height: bh, depth: bd))
            dr.add(HoloShape.box(x: cx, y: bh, z: cz, width: bw * 0.9, height: 3, depth: bd * 0.9, role: .secondary))
            dr.add(HoloShape.box(x: cx, y: bh, z: cz - bd * 0.34, width: bw * 0.3, height: 2, depth: bd * 0.12, role: .accent))
            dr.end()
            feats.append("Rest zone")
            placed = true
        }
        if s.hasAny(["shelf", "shelves", "shelving", "bookcase", "rack"]) {
            let sw = w * 0.24, sd = d * 0.1, sh = h * 0.58
            let cx = hw - sw / 2 - w * 0.06, cz = -hd + sd / 2 + 2
            dr.begin("Shelving", "Storage wall")
            dr.setAnchor(HoloPoint(cx, sh, cz + sd / 2))
            dr.add(HoloShape.box(x: cx, y: 0, z: cz, width: sw, height: sh, depth: sd))
            for i in 1..<4 {
                let y = sh * Double(i) / 4
                dr.line(HoloPoint(cx - sw / 2, y, cz + sd / 2), HoloPoint(cx + sw / 2, y, cz + sd / 2), .secondary)
            }
            dr.end()
            feats.append("Storage wall")
            placed = true
        }
        if s.hasAny(["car", "kart", "vehicle"]) {
            let cw = w * 0.42, cd = d * 0.48, ch = h * 0.2
            dr.begin("Vehicle", "Garage bay")
            dr.setAnchor(HoloPoint(0, ch, 0))
            dr.add(HoloShape.box(x: 0, y: 0, z: 0, width: cw, height: ch, depth: cd))
            dr.add(HoloShape.box(x: 0, y: ch, z: -cd * 0.06, width: cw * 0.72, height: ch * 0.6, depth: cd * 0.5, role: .secondary))
            dr.end()
            feats.append("Vehicle bay")
            placed = true
        }
        if s.has("window") {
            let wx = hw * 0.42, ww = w * 0.2, wy = h * 0.6, wh = h * 0.28
            dr.begin("Window", "Daylight opening")
            dr.setAnchor(HoloPoint(wx, wy + wh / 2, -hd))
            dr.add(HoloShape.rectXY(x0: wx - ww / 2, x1: wx + ww / 2, y0: wy, y1: wy + wh, z: -hd + 0.1, role: .accent))
            dr.line(HoloPoint(wx, wy, -hd + 0.1), HoloPoint(wx, wy + wh, -hd + 0.1), .accent)
            dr.line(HoloPoint(wx - ww / 2, wy + wh / 2, -hd + 0.1), HoloPoint(wx + ww / 2, wy + wh / 2, -hd + 0.1), .accent)
            dr.end()
            feats.append("Window")
            placed = true
        }
        if s.has("door") {
            let dx = -hw * 0.42, dw = w * 0.12, dh = h * 0.72
            dr.begin("Door", "Entry opening")
            dr.setAnchor(HoloPoint(dx, dh / 2, -hd))
            dr.add(HoloShape.rectXY(x0: dx - dw / 2, x1: dx + dw / 2, y0: 0, y1: dh, z: -hd + 0.1, role: .detail))
            dr.end()
            feats.append("Door")
            placed = true
        }
        if s.hasAny(["light", "lamp", "led", "ceiling"]) {
            dr.begin("Lighting", "Ceiling bar")
            dr.setAnchor(HoloPoint(0, h * 0.98, 0))
            dr.add(HoloShape.box(x: 0, y: h * 0.96, z: 0, width: w * 0.32, height: 1.5, depth: d * 0.08, role: .accent))
            dr.end()
            feats.append("Ceiling light")
            placed = true
        }
        if !placed {
            dr.begin("Build zone", "Marked floor slot")
            dr.setAnchor(HoloPoint(0, 0, d * 0.12))
            dr.add(HoloShape.rectXZ(x0: -w * 0.22, x1: w * 0.22, z0: -d * 0.08, z1: d * 0.26, y: 0.2, role: .accent))
            dr.end()
        }
        feats.append("Floor grid")
    }
}
