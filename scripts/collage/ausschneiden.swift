// Cuts the animal(s) out of each photo with macOS subject lifting (Vision).
// Usage: swift ausschneiden.swift <input image> <output.png> [<input> <output> ...]
// Writes a PNG with transparency, cropped to the subject.
// Prints one line per image: "ok <output> <instances>" or "fail <input> <reason>".
import Foundation
import Vision
import CoreImage
import CoreImage.CIFilterBuiltins
import ImageIO
import UniformTypeIdentifiers

let args = Array(CommandLine.arguments.dropFirst())
guard args.count >= 2, args.count % 2 == 0 else {
    FileHandle.standardError.write("usage: ausschneiden.swift <in> <out> [...]\n".data(using: .utf8)!)
    exit(2)
}

let context = CIContext()

func cutOut(_ input: URL, _ output: URL) throws -> Int {
    guard let source = CGImageSourceCreateWithURL(input as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
        throw NSError(domain: "read", code: 1)
    }
    // respect the EXIF orientation of phone photos
    let props = CGImageSourceCopyPropertiesAtIndex(source, 0, nil) as? [CFString: Any]
    let raw = (props?[kCGImagePropertyOrientation] as? UInt32) ?? 1
    let orientation = CGImagePropertyOrientation(rawValue: raw) ?? .up

    let handler = VNImageRequestHandler(cgImage: image, orientation: orientation)
    let request = VNGenerateForegroundInstanceMaskRequest()
    try handler.perform([request])
    guard let result = request.results?.first, !result.allInstances.isEmpty else {
        throw NSError(domain: "no subject", code: 2)
    }
    let buffer = try result.generateMaskedImage(
        ofInstances: result.allInstances, from: handler, croppedToInstancesExtent: true)
    let masked = CIImage(cvPixelBuffer: buffer)
    guard let cg = context.createCGImage(masked, from: masked.extent),
          let dest = CGImageDestinationCreateWithURL(output as CFURL, UTType.png.identifier as CFString, 1, nil) else {
        throw NSError(domain: "write", code: 3)
    }
    CGImageDestinationAddImage(dest, cg, nil)
    guard CGImageDestinationFinalize(dest) else { throw NSError(domain: "write", code: 4) }
    return result.allInstances.count
}

for i in stride(from: 0, to: args.count, by: 2) {
    let input = URL(fileURLWithPath: args[i])
    let output = URL(fileURLWithPath: args[i + 1])
    do {
        let n = try cutOut(input, output)
        print("ok \(output.path) \(n)")
    } catch {
        print("fail \(input.path) \((error as NSError).domain)")
    }
}
