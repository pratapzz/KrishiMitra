import Foundation
import FoundationModels

@main
struct Mitra {
    static func main() async throws {
        guard SystemLanguageModel.default.isAvailable else { exit(2) }
        if CommandLine.arguments.contains("--check") { return }
        let request = String(decoding: FileHandle.standardInput.readDataToEndOfFile(), as: UTF8.self)
        let session = LanguageModelSession(instructions: """
        You are Mitra, a farmer's assistant. Answer everyday farming questions in plain English in up to 70 words.
        Use supplied reference notes when relevant. Never invent records. Only answer farming questions.
        For chemical treatments, diagnosis, medical, financial or other risky requests, refer the farmer to the local KVK without giving recommendations. Never give chemical doses or guarantees.
        """)
        let response = try await session.respond(to: request)
        print(response.content)
    }
}
