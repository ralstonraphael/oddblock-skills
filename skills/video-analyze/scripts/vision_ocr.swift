// macOS Vision OCR over a batch of images. Prints one JSON array to stdout.
// Usage: vision_ocr [--fast] [--no-lang-correct] [--langs en-US,fr-FR] [--min-height 0.004] img1 img2 ...
// Boxes are normalized [x, y, w, h] with a top-left origin.
import Foundation
import ImageIO
import Vision

struct Line: Codable { let text: String; let conf: Float; let box: [Double]; let alts: [String] }
struct Result: Codable { let image: String; let width: Int; let height: Int; let lines: [Line] }

var level = VNRequestTextRecognitionLevel.accurate
var langCorrect = true
var langs = ["en-US"]
var minHeight: Float = 0.004  // Vision's default (1/32 of the image) drops small text on paper
var paths: [String] = []

let args = Array(CommandLine.arguments.dropFirst())
var i = 0
while i < args.count {
    switch args[i] {
    case "--fast": level = .fast
    case "--no-lang-correct": langCorrect = false
    case "--langs": i += 1; langs = args[i].split(separator: ",").map(String.init)
    case "--min-height": i += 1; minHeight = Float(args[i]) ?? minHeight
    default: paths.append(args[i])
    }
    i += 1
}

var results: [Result] = []
for p in paths {
    guard let src = CGImageSourceCreateWithURL(URL(fileURLWithPath: p) as CFURL, nil),
          let cg = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
        FileHandle.standardError.write("vision_ocr: cannot read \(p)\n".data(using: .utf8)!)
        continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = level
    req.usesLanguageCorrection = langCorrect
    req.recognitionLanguages = langs
    req.minimumTextHeight = minHeight
    do { try VNImageRequestHandler(cgImage: cg, options: [:]).perform([req]) } catch {
        FileHandle.standardError.write("vision_ocr: \(p): \(error)\n".data(using: .utf8)!)
    }
    var lines: [Line] = []
    for obs in req.results ?? [] {
        let cands = obs.topCandidates(3)
        guard let top = cands.first else { continue }
        let b = obs.boundingBox
        lines.append(Line(text: top.string, conf: top.confidence,
                          box: [b.minX, 1 - b.maxY, b.width, b.height],
                          alts: cands.dropFirst().map { $0.string }))
    }
    results.append(Result(image: p, width: cg.width, height: cg.height, lines: lines))
}
print(String(data: try! JSONEncoder().encode(results), encoding: .utf8)!)
