import Foundation

extension HoloEngine {
    static func buildDesk(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let topT = min(max(h * 0.05, 2.5), 5)
        let topY = h - topT
        let standing = s.hasAny(["standing", "adjustable"]) || s.phrase("sit", "stand")
        let shoe = s.hasAny(["shoe", "shoes", "sneaker", "sneakers"])
        let wheels = s.hasAny(["wheel", "wheels", "caster", "casters", "rolling"])
        let glass = s.has("glass")
        let led = s.hasAny(["led", "light", "lights", "lamp", "glow", "strip"])
        let tray = s.hasAny(["cable", "cables", "wire", "wires", "charging", "charger"])
        let keyboard = s.hasAny(["keyboard"])
        let cup = s.hasAny(["cup", "mug", "drink", "drinks"])
        let peg = s.hasAny(["pegboard", "backboard", "panel", "peg"])
        let shelfWanted = s.hasAny(["shelf", "shelves", "riser", "hutch", "monitor"])
        let drawerCount = s.hasAny(["drawer", "drawers"]) ? s.count(["drawer", "drawers"], 2) : (standing ? 0 : 2 + Int(s.seed % 2))
        let wheelH = wheels ? min(5, h * 0.08) : 0
        let leg = min(max(min(w, d) * 0.06, 3), 6)
        let inset = min(w, d) * 0.06 + 2
        let legX = max(leg / 2 + 1, w / 2 - inset - leg / 2)
        let legZ = max(leg / 2 + 1, d / 2 - inset - leg / 2)

        dr.begin("Frame", standing ? "Twin motor columns" : "Steel leg frame")
        dr.setAnchor(HoloPoint(0, topY * 0.6, d / 2))
        if standing {
            let colW = min(max(w * 0.06, 5), 9)
            let footH = max(2.5, wheelH > 0 ? wheelH + 2 : 4)
            for sx in [-1.0, 1.0] {
                let cx = sx * w * 0.3
                dr.add(HoloShape.box(x: cx, y: footH, z: 0, width: colW, height: max(2, topY - footH), depth: colW * 1.3))
                dr.add(HoloShape.box(x: cx, y: wheelH, z: 0, width: colW * 1.4, height: footH - wheelH, depth: d * 0.62, role: .secondary))
            }
            dr.add(HoloShape.box(x: 0, y: max(footH, h * 0.34), z: 0, width: w * 0.54, height: 3.5, depth: 4, role: .secondary))
            dr.add(HoloShape.box(x: w * 0.34, y: topY - 3, z: d / 2 - 3.5, width: min(10, w * 0.12), height: 1.5, depth: 4, role: .accent))
            feats.append("Sit-stand frame")
        } else {
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: sx * legX, y: wheelH, z: sz * legZ, width: leg, height: max(1, topY - wheelH), depth: leg))
                }
            }
            let railH = min(max(topY * 0.08, 2), 4)
            let railY = topY - railH - 1
            dr.add(HoloShape.box(x: 0, y: railY, z: legZ, width: max(2, legX * 2), height: railH, depth: leg * 0.8, role: .secondary))
            dr.add(HoloShape.box(x: 0, y: railY, z: -legZ, width: max(2, legX * 2), height: railH, depth: leg * 0.8, role: .secondary))
            dr.add(HoloShape.box(x: legX, y: railY, z: 0, width: leg * 0.8, height: railH, depth: max(2, legZ * 2), role: .secondary))
            dr.add(HoloShape.box(x: -legX, y: railY, z: 0, width: leg * 0.8, height: railH, depth: max(2, legZ * 2), role: .secondary))
        }
        dr.end()
        if wheels {
            dr.begin("Casters", "Locking wheels")
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: sx * legX, y: 0, z: sz * legZ, width: leg * 1.25, height: wheelH, depth: leg * 1.5, role: .secondary))
                }
            }
            dr.end()
            feats.append("Locking casters")
        }

        dr.begin("Top", "\(HoloFormat.cm(w)) x \(HoloFormat.cm(d)) worktop")
        dr.setAnchor(HoloPoint(0, topY + topT / 2, d / 2))
        dr.add(HoloShape.box(x: 0, y: topY, z: 0, width: w, height: topT, depth: d))
        if glass {
            dr.add(HoloShape.rectXZ(x0: -w * 0.4, x1: w * 0.4, z0: -d * 0.36, z1: d * 0.36, y: h + 0.05, role: .accent))
            feats.append("Glass top")
        }
        dr.end()

        let canPedestal = !standing && drawerCount > 0
        let pedW = min(max(w * 0.32, 14), 42)
        let pedD = d * 0.8
        let pedH = topY - 0.5 - wheelH
        let pedCX = max(-w * 0.08, w / 2 - inset - leg - pedW / 2)
        if canPedestal && pedH > 10 {
            let pedY = wheelH
            dr.begin("Drawer unit", "\(drawerCount) soft-close drawers")
            dr.setAnchor(HoloPoint(pedCX, pedY + pedH * 0.6, pedD / 2))
            dr.add(HoloShape.box(x: pedCX, y: pedY, z: 0, width: pedW, height: pedH, depth: pedD, role: .secondary))
            let rowH = pedH / Double(drawerCount)
            for i in 0..<drawerCount {
                let fy = pedY + Double(i) * rowH + 1.2
                let fh = max(1.5, rowH - 2.4)
                dr.add(HoloShape.box(x: pedCX, y: fy, z: pedD / 2 + 0.7, width: pedW * 0.9, height: fh, depth: 1.2, role: .detail))
                let hy = fy + fh * 0.5
                dr.line(HoloPoint(pedCX - pedW * 0.16, hy, pedD / 2 + 1.5), HoloPoint(pedCX + pedW * 0.16, hy, pedD / 2 + 1.5), .accent)
            }
            dr.end()
            feats.append("Drawers x\(drawerCount)")
        }

        if shoe {
            let leftInner = -w / 2 + inset + leg
            let rightInner = pedCX - pedW / 2 - 2
            let rackW = max(16, rightInner - leftInner - 2)
            let rackCX = leftInner + 1 + rackW / 2
            let rackD = d * 0.82
            let boardT = 2.0
            let shelfY1 = max(wheelH + h * 0.14, 10)
            let shelfY2 = min(topY - 12, max(shelfY1 + 12, h * 0.42))
            dr.begin("Shoe rack", "Two slatted shoe shelves")
            dr.setAnchor(HoloPoint(rackCX, shelfY2, rackD / 2))
            for y in [shelfY1, shelfY2] where y + 2 < topY {
                dr.add(HoloShape.box(x: rackCX, y: y, z: 0, width: rackW, height: boardT, depth: rackD, role: .detail))
            }
            for sx in [-1.0, 1.0] {
                let rx = rackCX + sx * (rackW / 2 - 1.2)
                dr.add(HoloShape.box(x: rx, y: wheelH, z: 0, width: 2.2, height: max(4, shelfY2 - wheelH), depth: rackD, role: .secondary))
            }
            dr.end()
            dr.begin("Footwear", "2 pairs on display")
            dr.setAnchor(HoloPoint(rackCX, shelfY1 + 4, rackD / 2))
            let soleW = min(9, rackW * 0.24)
            let soleD = min(24, rackD * 0.82)
            for y in [shelfY1 + boardT, shelfY2 + boardT] where y + 8 < topY {
                for sx in [-1.0, 1.0] {
                    let x = rackCX + sx * rackW * 0.2
                    dr.add(HoloShape.box(x: x, y: y, z: 0.4, width: soleW, height: 2.4, depth: soleD, role: .accent))
                    dr.add(HoloShape.box(x: x, y: y + 2.4, z: -soleD * 0.18, width: soleW * 0.86, height: 5.6, depth: soleD * 0.52, role: .accent))
                }
            }
            dr.end()
            feats.append("Shoe rack")
        }
        if shelfWanted && !shoe {
            let shelfY = max(wheelH + h * 0.3, 16)
            dr.begin("Under-shelf", "Storage shelf")
            dr.setAnchor(HoloPoint(-w * 0.18, shelfY, d * 0.3))
            dr.add(HoloShape.box(x: -w * 0.22, y: shelfY, z: 0, width: w * 0.36, height: 2, depth: d * 0.75, role: .secondary))
            dr.end()
            feats.append("Storage shelf")
        }
        if tray {
            dr.begin("Cable tray", "Under-desk cable channel")
            dr.setAnchor(HoloPoint(0, topY - 5, -d / 2 + 5))
            dr.add(HoloShape.box(x: 0, y: max(2, topY - 6), z: -d / 2 + 5, width: w * 0.7, height: 3, depth: 5, role: .secondary))
            dr.end()
            feats.append("Cable tray")
        }
        if keyboard {
            let trayY = max(2, topY - 9)
            dr.begin("Keyboard tray", "Slide-out tray")
            dr.setAnchor(HoloPoint(0, trayY, d / 2 - 8))
            dr.add(HoloShape.box(x: 0, y: trayY, z: d / 2 - min(11, d * 0.2), width: w * 0.52, height: 1.6, depth: min(20, d * 0.42), role: .secondary))
            dr.end()
            feats.append("Keyboard tray")
        }
        if led {
            dr.begin("LED strip", "Under-lip task light")
            dr.setAnchor(HoloPoint(0, topY - 1.5, d / 2 - 2))
            dr.add(HoloShape.box(x: 0, y: max(0.5, topY - 2.3), z: d / 2 - 2.2, width: w * 0.82, height: 0.9, depth: 1.2, role: .accent))
            dr.end()
            feats.append("LED strip")
        }
        if peg {
            let pegH = max(12, topY * 0.62)
            dr.begin("Pegboard", "Tool back panel")
            dr.setAnchor(HoloPoint(0, min(topY - 2, pegH + 8), -d / 2 + 1.2))
            dr.add(HoloShape.box(x: 0, y: max(wheelH + 2, topY - pegH - 2), z: -d / 2 + 1.2, width: w * 0.76, height: pegH, depth: 1.2, role: .secondary))
            dr.end()
            feats.append("Pegboard")
        }
        if cup {
            dr.begin("Cup holder", "Ring mount")
            dr.setAnchor(HoloPoint(w / 2 - 10, h, d * 0.2))
            dr.add(HoloShape.ring(cx: w / 2 - 10, cy: h, cz: d * 0.2, radius: min(4.5, w * 0.06), segments: 16, role: .accent))
            dr.end()
            feats.append("Cup holder")
        }
    }

    static func buildShelf(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let t = min(max(w * 0.03, 1.6), 3.2)
        let wheels = s.hasAny(["wheel", "wheels", "caster", "casters", "rolling"])
        let baseY = wheels ? min(4, h * 0.05) : 0
        let shoe = s.hasAny(["shoe", "shoes", "sneaker", "sneakers"])
        let books = s.hasAny(["book", "books", "bookcase", "bookshelf", "library"])
        let boardCount = min(max(s.count(["shelf", "shelves", "tier", "tiers", "level", "levels"], 4 + Int(s.seed % 2)), 2), 7)
        let topY = h - t
        let innerBottom = baseY + t
        let innerTop = topY
        let usable = max(1, innerTop - innerBottom - t)
        var midYs: [Double] = []
        if boardCount > 2 {
            for i in 1..<(boardCount - 1) {
                let frac = Double(i) / Double(boardCount - 1)
                midYs.append(innerBottom + usable * frac)
            }
        }
        dr.begin("Frame", "\(boardCount) shelf uprights")
        dr.setAnchor(HoloPoint(-w / 2 + t / 2, h * 0.55, d / 2))
        for sx in [-1.0, 1.0] {
            dr.add(HoloShape.box(x: sx * (w / 2 - t / 2), y: baseY, z: 0, width: t, height: max(2, h - baseY), depth: d))
        }
        dr.add(HoloShape.box(x: 0, y: topY, z: 0, width: w, height: t, depth: d))
        dr.add(HoloShape.box(x: 0, y: baseY, z: 0, width: w, height: t, depth: d, role: .secondary))
        dr.end()
        if wheels {
            dr.begin("Casters", "Locking wheels")
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: sx * (w / 2 - 6), y: 0, z: sz * (d / 2 - 4), width: 4, height: baseY, depth: 4, role: .secondary))
                }
            }
            dr.end()
            feats.append("Locking casters")
        }
        dr.begin("Shelves", "\(boardCount) tiers")
        dr.setAnchor(HoloPoint(0, (midYs.first ?? h * 0.5) + t, d / 2))
        for y in midYs {
            dr.add(HoloShape.box(x: 0, y: y, z: 0, width: max(2, w - t * 2), height: t, depth: max(2, d - 1), role: .secondary))
        }
        dr.end()
        var gaps: [(top: Double, clearance: Double)] = []
        let allBoards = [baseY] + midYs + [topY]
        for i in 0..<(allBoards.count - 1) {
            let top = allBoards[i] + t
            let clearance = allBoards[i + 1] - top
            if clearance > 10 { gaps.append((top, clearance)) }
        }
        if shoe {
            dr.begin("Footwear", "Shoes on display")
            dr.setAnchor(HoloPoint(0, (gaps.first?.top ?? 10) + 4, d / 2))
            let soleW = min(9, w * 0.22)
            let soleD = min(24, d * 0.82)
            var placed = 0
            for gap in gaps where gap.clearance > 12 && placed < 6 {
                for sx in [-1.0, 1.0] where placed < 6 {
                    let y = gap.top
                    dr.add(HoloShape.box(x: sx * w * 0.2, y: y, z: 0.4, width: soleW, height: 2.4, depth: soleD, role: .accent))
                    dr.add(HoloShape.box(x: sx * w * 0.2, y: y + 2.4, z: -soleD * 0.18, width: soleW * 0.86, height: min(5.6, soleD * 0.25), depth: soleD * 0.52, role: .accent))
                    placed += 1
                }
            }
            dr.end()
            feats.append("Shoe rack")
        }
        if books {
            dr.begin("Books", "Reference row")
            dr.setAnchor(HoloPoint(w * 0.2, (gaps.first?.top ?? 10) + 8, d / 2))
            var placed = 0
            for gap in gaps where gap.clearance > 18 && placed < 8 {
                let maxH = min(22, gap.clearance - 2)
                for k in 0..<4 where placed < 8 {
                    let bw = 2.0 + Double((k + Int(s.seed % 2)) % 2)
                    let bh = max(8, maxH - Double((k + Int(s.seed % 3)) % 4))
                    let x = -w * 0.2 + Double(k) * (bw + 1.1)
                    dr.add(HoloShape.box(x: x, y: gap.top, z: d * 0.06, width: bw, height: bh, depth: d * 0.55, role: .accent))
                    placed += 1
                }
            }
            dr.end()
            feats.append("Books")
        }
    }

    static func buildChair(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, d = s.d, h = s.h
        let seatH = h * 0.46
        let seatT = min(max(h * 0.05, 3), 6)
        let legT = min(max(w * 0.07, 2.5), 4.5)
        let inset = min(w, d) * 0.08
        let office = s.hasAny(["office", "gaming", "swivel", "rolling", "wheels", "wheel", "caster", "casters"]) || s.has("armrest")
        let stool = s.has("stool") || s.has("bar")
        let arms = s.hasAny(["arm", "arms", "armrest", "armrests", "office", "gaming"])
        dr.begin("Base", office ? "Five-star swivel base" : "Four-leg frame")
        dr.setAnchor(HoloPoint(0, seatH * 0.5, d / 2))
        if office {
            let baseR = min(w, d) * 0.36
            dr.add(HoloShape.cylinder(cx: 0, bottomY: 0, cz: 0, radius: min(3, w * 0.07), height: max(2, seatH - seatT * 2), segments: 12, role: .secondary))
            dr.add(HoloShape.ring(cx: 0, cy: 2, cz: 0, radius: baseR, segments: 20, role: .secondary))
            for i in 0..<5 {
                let a = 2 * Double.pi * Double(i) / 5
                dr.add(HoloShape.box(x: cos(a) * baseR * 0.72, y: 0, z: sin(a) * baseR * 0.72, width: baseR * 0.5, height: 4, depth: 4, role: .secondary))
            }
            feats.append("Swivel base")
        } else {
            for sx in [-1.0, 1.0] {
                for sz in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: sx * (w / 2 - inset - legT / 2), y: 0, z: sz * (d / 2 - inset - legT / 2), width: legT, height: max(2, seatH - seatT), depth: legT))
                }
            }
            let rY = (seatH - seatT) * 0.35
            dr.line(HoloPoint(-w / 2 + inset, rY, d / 2 - inset), HoloPoint(w / 2 - inset, rY, d / 2 - inset), .secondary)
            dr.line(HoloPoint(-w / 2 + inset, rY, -d / 2 + inset), HoloPoint(w / 2 - inset, rY, -d / 2 + inset), .secondary)
        }
        dr.end()
        dr.begin("Seat", "\(HoloFormat.cm(w)) x \(HoloFormat.cm(d)) seat")
        dr.setAnchor(HoloPoint(0, seatH, d / 2))
        dr.add(HoloShape.box(x: 0, y: seatH - seatT, z: 0, width: w, height: seatT, depth: d))
        dr.add(HoloShape.box(x: 0, y: seatH, z: 0, width: w * 0.84, height: 1.6, depth: d * 0.8, role: .accent))
        dr.end()
        if stool {
            dr.begin("Footrest", "Ring brace")
            dr.setAnchor(HoloPoint(0, seatH * 0.35, d / 2))
            dr.add(HoloShape.ring(cx: 0, cy: seatH * 0.35, cz: 0, radius: min(w, d) * 0.33, segments: 20, role: .accent))
            dr.end()
        } else {
            let backT = min(max(d * 0.08, 2), 5)
            let backH = max(2, h - seatH)
            dr.begin("Backrest", "\(HoloFormat.cm(backH)) back panel")
            dr.setAnchor(HoloPoint(0, seatH + backH * 0.65, -d / 2 + backT))
            dr.add(HoloShape.box(x: 0, y: seatH, z: -d / 2 + backT / 2, width: w * 0.86, height: backH, depth: backT))
            dr.add(HoloShape.rectXY(x0: -w * 0.3, x1: w * 0.3, y0: seatH + backH * 0.25, y1: seatH + backH * 0.78, z: -d / 2 + backT + 0.05, role: .detail))
            dr.end()
            if arms {
                let armH = seatH + min(backH * 0.55, 22)
                dr.begin("Armrests", "Padded arm supports")
                dr.setAnchor(HoloPoint(w / 2 - 3, armH, 0))
                for sx in [-1.0, 1.0] {
                    dr.add(HoloShape.box(x: sx * (w / 2 - 3), y: armH - 2.5, z: 0, width: 5, height: 2.5, depth: d * 0.55, role: .secondary))
                    dr.add(HoloShape.box(x: sx * (w / 2 - 3), y: seatH, z: -d * 0.2, width: 2.2, height: max(2, armH - 2.5 - seatH), depth: 2.2, role: .secondary))
                }
                dr.end()
                feats.append("Armrests")
            }
        }
    }
}
