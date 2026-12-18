// Render the app badge using the same portrait viewport for Android and web.
// Run from the repository root with swift scripts/AppIcon.swift on macOS.
import AppKit
let root = URL(fileURLWithPath: "frontend/public")
guard let farmer = NSImage(contentsOf:root.appendingPathComponent("mitra/farmer.png")),
      let bitmap = NSBitmapImageRep(bitmapDataPlanes:nil,pixelsWide:512,pixelsHigh:512,
        bitsPerSample:8,samplesPerPixel:4,hasAlpha:true,isPlanar:false,colorSpaceName:.deviceRGB,
        bytesPerRow:0,bitsPerPixel:0) else { fatalError("Missing portrait") }
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep:bitmap)
NSGraphicsContext.current?.imageInterpolation = .high
let box = CGRect(x:0,y:0,width:512,height:512)
NSColor(srgbRed:0.08,green:0.24,blue:0.25,alpha:1).setFill()
NSBezierPath(ovalIn:box).fill()
NSColor(srgbRed:1,green:0.79,blue:0.31,alpha:1).setFill()
NSBezierPath(ovalIn:box.insetBy(dx:12,dy:12)).fill()
NSBezierPath(ovalIn:box.insetBy(dx:30,dy:30)).addClip()
let scale = 452.0/444
farmer.draw(in:CGRect(x:256-495*scale,y:482-1536*scale,width:1024*scale,height:1536*scale))
NSGraphicsContext.restoreGraphicsState()
try bitmap.representation(using:.png,properties:[:])!.write(to:root.appendingPathComponent("krishimitra-logo.png"))
