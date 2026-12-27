import Foundation

// "Gremlin drive": a Gizmo-style gremlin in a toy kart racing through a
// department store aisle. Every part is local wireframe geometry, offline.

extension HoloEngine {
    static func buildGremlin(_ s: HoloSpec, _ dr: inout HoloDraft, _ feats: inout [String]) {
        let w = s.w, h = s.h, d = s.d
        let shelfDepth = max(4, d * 0.16)
        let shelfHeight = h * 0.78
        let sideZ = d * 0.34
        let laneHalf = shelfDepth * 0.9
        let levels: [Double] = [h * 0.20, h * 0.38, h * 0.56]
        let shelfFace = sideZ + shelfDepth * 0.60

        dr.begin("Aisle", "Department store floor lane")
        dr.setAnchor(HoloPoint(-w * 0.34, 0.4, 0))
        dr.add(HoloShape.rectXZ(x0: -w * 0.46, x1: w * 0.46, z0: -laneHalf * 3, z1: laneHalf * 3, y: 0))
        for i in 0..<6 {
            let x = -w * 0.42 + Double(i) * w * 0.16
            dr.line(HoloPoint(x, 0.2, -laneHalf * 2.6), HoloPoint(x + w * 0.06, 0.2, -laneHalf * 2.6), .detail)
            dr.line(HoloPoint(x, 0.2, laneHalf * 2.6), HoloPoint(x + w * 0.06, 0.2, laneHalf * 2.6), .detail)
        }
        for i in 0..<4 {
            let x = -w * 0.26 + Double(i) * w * 0.17
            dr.line(HoloPoint(x, 0.3, -laneHalf * 1.4), HoloPoint(x + w * 0.04, 0.3, 0), .detail)
            dr.line(HoloPoint(x + w * 0.04, 0.3, 0), HoloPoint(x, 0.3, laneHalf * 1.4), .detail)
        }
        dr.end()

        dr.begin("Shelves", "Department store shelves on both sides")
        dr.setAnchor(HoloPoint(-w * 0.32, shelfHeight * 0.7, sideZ + shelfDepth))
        for side in [-1.0, 1.0] {
            let z = side * sideZ
            let face = side * shelfFace
            for x in [-w * 0.34, 0.0, w * 0.34] {
                dr.add(HoloShape.box(x: x, y: 0, z: z, width: w * 0.28, height: shelfHeight, depth: shelfDepth, role: .secondary))
            }
            for y in levels {
                dr.line(HoloPoint(-w * 0.46, y, face), HoloPoint(w * 0.46, y, face), .detail)
            }
            for i in 0..<7 {
                let x = -w * 0.39 + Double(i) * w * 0.13
                let base = levels[i % levels.count]
                dr.add(HoloShape.box(x: x, y: base, z: face, width: w * 0.055, height: h * 0.07, depth: 1.5, role: .detail))
                dr.line(HoloPoint(x - w * 0.022, base + h * 0.082, face + side * 0.2), HoloPoint(x + w * 0.022, base + h * 0.082, face + side * 0.2), .accent)
            }
        }
        dr.end()

        dr.begin("Signs", "Hanging store signs overhead")
        dr.setAnchor(HoloPoint(0, h * 0.92, 0))
        for x in [-w * 0.3, 0.0, w * 0.3] {
            dr.add(HoloShape.rectXY(x0: x - w * 0.09, x1: x + w * 0.09, y0: h * 0.86, y1: h * 0.95, z: 0, role: .accent))
            dr.line(HoloPoint(x - w * 0.055, h * 0.95, 0), HoloPoint(x - w * 0.055, h, 0), .detail)
            dr.line(HoloPoint(x + w * 0.055, h * 0.95, 0), HoloPoint(x + w * 0.055, h, 0), .detail)
        }
        dr.end()

        dr.begin("Lights", "Ceiling strip lights")
        dr.setAnchor(HoloPoint(-w * 0.38, h * 0.985, 0))
        for i in 0..<5 {
            let x = -w * 0.38 + Double(i) * w * 0.19
            dr.line(HoloPoint(x - w * 0.05, h * 0.985, 0), HoloPoint(x + w * 0.05, h * 0.985, 0), .accent)
            dr.line(HoloPoint(x - w * 0.03, h * 0.978, 0), HoloPoint(x + w * 0.03, h * 0.978, 0), .detail)
        }
        dr.end()

        let wheelR = max(2.5, h * 0.09)
        let wheelBase = w * 0.15
        let bodyBottom = wheelR * 1.15
        let bodyTop = bodyBottom + h * 0.17
        let frontZ = d * 0.065 + 0.08

        dr.begin("Car", "Gizmo's getaway kart")
        dr.setAnchor(HoloPoint(0, h * 0.28, 0))
        dr.add(HoloShape.box(x: 0, y: bodyBottom, z: 0, width: w * 0.30, height: h * 0.17, depth: d * 0.16, role: .primary))
        dr.add(HoloShape.box(x: -w * 0.06, y: bodyTop, z: 0, width: w * 0.15, height: h * 0.10, depth: d * 0.13, role: .secondary))
        dr.add(HoloShape.box(x: w * 0.14, y: bodyBottom, z: 0, width: w * 0.05, height: h * 0.09, depth: d * 0.14, role: .accent))
        dr.add(HoloShape.box(x: w * 0.07, y: bodyBottom + h * 0.165, z: 0, width: w * 0.09, height: h * 0.022, depth: d * 0.15, role: .accent))
        dr.line(HoloPoint(-w * 0.02, bodyTop + h * 0.05, 0), HoloPoint(-w * 0.08, bodyTop + h * 0.13, 0), .secondary)
        dr.line(HoloPoint(w * 0.035, bodyTop + h * 0.05, 0), HoloPoint(-w * 0.08, bodyTop + h * 0.13, 0), .secondary)
        dr.add(HoloShape.rectXY(x0: -w * 0.11, x1: -w * 0.01, y0: bodyTop + h * 0.03, y1: bodyTop + h * 0.085, z: frontZ, role: .detail))
        for side in [-1.0, 1.0] {
            dr.add(HoloShape.ring(cx: w * 0.135, cy: bodyBottom + h * 0.11, cz: side * d * 0.05, radius: h * 0.022, segments: 8, front: true, role: .accent))
        }
        dr.add(HoloShape.box(x: w * 0.15, y: bodyBottom, z: 0, width: w * 0.012, height: h * 0.045, depth: d * 0.05, role: .secondary))
        for side in [-1.0, 1.0] {
            dr.add(HoloShape.cone(cx: -w * 0.125, bottomY: bodyBottom + h * 0.05, cz: side * d * 0.04, bottomRadius: h * 0.022, topRadius: h * 0.005, height: h * 0.05, segments: 8, role: .detail))
        }
        dr.end()

        dr.begin("Wheels", "Spinning toy wheels")
        dr.setAnchor(HoloPoint(-wheelBase, wheelR, d * 0.09))
        for x in [-wheelBase, wheelBase] {
            for side in [-1.0, 1.0] {
                let z = side * (d * 0.08 + 0.6)
                dr.add(HoloShape.ring(cx: x, cy: wheelR, cz: z, radius: wheelR, segments: 14, front: true, role: .accent))
                dr.add(HoloShape.ring(cx: x, cy: wheelR, cz: z, radius: wheelR * 0.35, segments: 8, front: true, role: .secondary))
                for k in 0..<4 {
                    let a = Double(k) * Double.pi / 2
                    dr.line(HoloPoint(x + cos(a) * wheelR * 0.35, wheelR + sin(a) * wheelR * 0.35, z), HoloPoint(x + cos(a) * wheelR, wheelR + sin(a) * wheelR, z), .detail)
                }
            }
        }
        dr.end()

        let gx = -w * 0.06
        let torsoBottom = bodyTop + h * 0.04
        let headBase = torsoBottom + h * 0.11
        let headTop = headBase + h * 0.09
        let faceZ = d * 0.09 * 0.5 + 0.08

        dr.begin("Gizmo", "Gremlin driver with big ears")
        dr.setAnchor(HoloPoint(gx, headTop, 0))
        dr.add(HoloShape.box(x: gx, y: torsoBottom, z: 0, width: w * 0.06, height: h * 0.11, depth: d * 0.08, role: .secondary))
        dr.add(HoloShape.box(x: gx, y: headBase, z: 0, width: w * 0.075, height: h * 0.09, depth: d * 0.09, role: .primary))
        let earW = w * 0.035
        let earH = h * 0.14
        for side in [-1.0, 1.0] {
            let ex = gx + side * w * 0.035
            let tipX = ex + side * earW
            let tipY = headTop + earH
            dr.line(HoloPoint(ex + side * earW * 0.45, headTop, 0), HoloPoint(tipX, tipY, 0), .accent)
            dr.line(HoloPoint(ex - side * earW * 0.55, headTop, 0), HoloPoint(tipX, tipY, 0), .accent)
            dr.line(HoloPoint(ex - side * earW * 0.55, headTop, 0), HoloPoint(ex + side * earW * 0.45, headTop, 0), .accent)
            dr.line(HoloPoint(ex, headTop + earH * 0.18, 0), HoloPoint(tipX - side * earW * 0.25, tipY - earH * 0.32, 0), .detail)
        }
        for side in [-1.0, 1.0] {
            dr.add(HoloShape.ring(cx: gx + side * w * 0.02, cy: headBase + h * 0.045, cz: faceZ, radius: h * 0.03, segments: 10, front: true, role: .accent))
        }
        dr.add(HoloShape.rectXY(x0: gx - w * 0.025, x1: gx + w * 0.025, y0: headBase + h * 0.012, y1: headBase + h * 0.026, z: faceZ, role: .detail))
        dr.add(HoloShape.ring(cx: -w * 0.1, cy: torsoBottom + h * 0.06, cz: d * 0.05, radius: h * 0.035, segments: 10, front: true, role: .accent))
        dr.line(HoloPoint(gx - w * 0.03, torsoBottom + h * 0.085, d * 0.04), HoloPoint(-w * 0.1 - h * 0.02, torsoBottom + h * 0.065, d * 0.05), .secondary)
        dr.line(HoloPoint(gx + w * 0.03, torsoBottom + h * 0.085, d * 0.04), HoloPoint(-w * 0.1 + h * 0.02, torsoBottom + h * 0.065, d * 0.05), .secondary)
        for side in [-1.0, 1.0] {
            dr.add(HoloShape.ring(cx: gx + side * w * 0.025, cy: torsoBottom + h * 0.012, cz: d * 0.05, radius: h * 0.017, segments: 8, front: true, role: .detail))
        }
        dr.line(HoloPoint(gx - w * 0.05, torsoBottom, 0), HoloPoint(gx - w * 0.05, torsoBottom - h * 0.03, 0), .detail)
        dr.line(HoloPoint(gx + w * 0.05, torsoBottom, 0), HoloPoint(gx + w * 0.05, torsoBottom - h * 0.03, 0), .detail)
        dr.end()

        dr.begin("Goods", "Spilled boxes and price tags")
        dr.setAnchor(HoloPoint(w * 0.28, h * 0.06, 0.4))
        for i in 0..<4 {
            let bx = (i % 2 == 0 ? 1.0 : -1.0) * (w * (0.26 + 0.05 * Double(i)))
            let bz = d * (i % 2 == 0 ? 0.035 : -0.03)
            dr.add(HoloShape.box(x: bx, y: 0, z: bz, width: w * 0.05, height: h * (0.035 + 0.01 * Double(i % 3)), depth: d * 0.05, role: .detail))
        }
        dr.end()

        feats.append("Gremlin driver")
        feats.append("Getaway kart")
        if s.hasAny(["department", "store", "stores", "aisle", "aisles"]) { feats.append("Department store") }
        if s.hasAny(["maniac", "speed", "speeding", "fast", "race", "racing", "chase", "chasing", "zoom", "zooming", "runaway"]) { feats.append("Full speed") }
        if s.hasAny(["shopping", "cart", "carts"]) { feats.append("Shopping cart") }
        feats.append("Spinning wheels")
        feats.append("Store shelves")
        feats.append("Aisle signs")
        feats.append("Chase lights")
        feats.append("Big ears")
        feats.append("Exhaust puffs")
    }
}
