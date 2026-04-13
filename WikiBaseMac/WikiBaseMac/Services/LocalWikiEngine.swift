import Foundation
import OSLog

private let logger = Logger(subsystem: "com.wikibase.mac", category: "LocalWikiEngine")

/// Self-contained wiki engine that runs entirely on-device.
/// Calls Claude CLI directly (uses your Max subscription) and stores wiki files locally.
/// No backend server needed.
@Observable
final class LocalWikiEngine {
    // MARK: - Storage paths
    let baseDir: URL
    let rawDir: URL
    let wikiDir: URL

    var isProcessing = false
    var lastError: String?

    private let claudePath: String

    init(
        baseDir: URL = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("WikiBase"),
        claudePath: String = "/usr/local/bin/claude"
    ) {
        self.baseDir = baseDir
        self.rawDir = baseDir.appendingPathComponent("raw")
        self.wikiDir = baseDir.appendingPathComponent("wiki")
        self.claudePath = claudePath

        // Create directories
        let fm = FileManager.default
        for dir in [rawDir, wikiDir,
                    wikiDir.appendingPathComponent("sources"),
                    wikiDir.appendingPathComponent("entities"),
                    wikiDir.appendingPathComponent("concepts"),
                    wikiDir.appendingPathComponent("analyses")] {
            try? fm.createDirectory(at: dir, withIntermediateDirectories: true)
        }
        logger.info("WikiBase dir: \(baseDir.path)")
    }

    // MARK: - Query

    /// Ask a question against the wiki. Uses Claude CLI with your Max subscription.
    func query(_ question: String) async throws -> QueryResponse {
        isProcessing = true
        defer { isProcessing = false }

        // Gather relevant wiki pages
        let pages = try listPages()
        let context = pages.prefix(15).map { page -> String in
            let content = (try? String(contentsOf: page.url, encoding: .utf8)) ?? ""
            return "--- \(page.title) ---\n\(content)\n"
        }.joined(separator: "\n")

        let prompt = """
        You are a knowledge base assistant. Answer the user's question using ONLY the wiki pages provided below.
        Cite your sources with [[Page Title]] wikilinks.
        If the wiki doesn't contain relevant info, say so.

        WIKI PAGES:
        \(context)

        USER QUESTION: \(question)
        """

        let answer = try await callClaude(prompt: prompt)

        return QueryResponse(
            answer: answer,
            sourcesUsed: pages.prefix(5).map { $0.title }
        )
    }

    // MARK: - Ingest

    /// Ingest a document: read it, create wiki pages via Claude.
    func ingest(fileURL: URL) async throws -> IngestResult {
        isProcessing = true
        defer { isProcessing = false }

        // Copy to raw/
        let destURL = rawDir.appendingPathComponent(fileURL.lastPathComponent)
        let fm = FileManager.default
        if !fm.fileExists(atPath: destURL.path) {
            try fm.copyItem(at: fileURL, to: destURL)
        }

        // Read the document
        let text = try String(contentsOf: fileURL, encoding: .utf8)

        // Get existing page titles for cross-referencing
        let existingPages = try listPages().map { $0.title }

        let prompt = """
        You are a wiki maintainer. Read the following document and create wiki pages.

        EXISTING WIKI PAGES: \(existingPages.joined(separator: ", "))

        INSTRUCTIONS:
        1. Create a source summary page
        2. Create/update entity pages for people, orgs, products mentioned
        3. Create/update concept pages for key ideas
        4. Use [[wikilinks]] to cross-reference
        5. Use YAML frontmatter with title, type, tags

        Respond with a JSON array of pages to create:
        [{"filename": "sources/doc-title.md", "content": "---\\ntitle: ...\\n---\\n# ..."},...]

        DOCUMENT:
        \(String(text.prefix(50000)))
        """

        let response = try await callClaude(prompt: prompt)

        // Parse the JSON response
        var pagesCreated = 0
        if let data = response.data(using: .utf8),
           let pages = try? JSONSerialization.jsonObject(with: data) as? [[String: String]] {
            for page in pages {
                if let filename = page["filename"], let content = page["content"] {
                    let url = wikiDir.appendingPathComponent(filename)
                    try? fm.createDirectory(at: url.deletingLastPathComponent(),
                                            withIntermediateDirectories: true)
                    try content.write(to: url, atomically: true, encoding: .utf8)
                    pagesCreated += 1
                }
            }
        }

        return IngestResult(filename: fileURL.lastPathComponent, pagesCreated: pagesCreated)
    }

    // MARK: - List pages

    func listPages() throws -> [WikiPageLocal] {
        let fm = FileManager.default
        guard let enumerator = fm.enumerator(at: wikiDir,
                                              includingPropertiesForKeys: [.isRegularFileKey],
                                              options: [.skipsHiddenFiles]) else {
            return []
        }

        var pages: [WikiPageLocal] = []
        for case let url as URL in enumerator {
            guard url.pathExtension == "md" else { continue }
            let content = (try? String(contentsOf: url, encoding: .utf8)) ?? ""
            let title = extractTitle(from: content) ?? url.deletingPathExtension().lastPathComponent
                .replacingOccurrences(of: "-", with: " ").capitalized
            let type = url.deletingLastPathComponent().lastPathComponent
            pages.append(WikiPageLocal(
                url: url,
                title: title,
                type: type,
                relativePath: url.path.replacingOccurrences(of: wikiDir.path + "/", with: "")
            ))
        }
        return pages.sorted { $0.title < $1.title }
    }

    // MARK: - Search

    func search(_ query: String) throws -> [WikiPageLocal] {
        let q = query.lowercased()
        return try listPages().filter { page in
            if page.title.lowercased().contains(q) { return true }
            let content = (try? String(contentsOf: page.url, encoding: .utf8)) ?? ""
            return content.lowercased().contains(q)
        }
    }

    // MARK: - Claude CLI

    private func callClaude(prompt: String, model: String = "sonnet") async throws -> String {
        try await withCheckedThrowingContinuation { continuation in
            DispatchQueue.global(qos: .userInitiated).async { [claudePath] in
                let process = Process()
                process.executableURL = URL(fileURLWithPath: claudePath)
                process.arguments = [
                    "-p", prompt,
                    "--output-format", "text",
                    "--model", model,
                    "--max-turns", "1",
                    "--no-input",
                ]

                let pipe = Pipe()
                let errPipe = Pipe()
                process.standardOutput = pipe
                process.standardError = errPipe

                do {
                    try process.run()
                    process.waitUntilExit()

                    let data = pipe.fileHandleForReading.readDataToEndOfFile()
                    let output = String(data: data, encoding: .utf8)?.trimmingCharacters(in: .whitespacesAndNewlines) ?? ""

                    if process.terminationStatus != 0 {
                        let errData = errPipe.fileHandleForReading.readDataToEndOfFile()
                        let errStr = String(data: errData, encoding: .utf8) ?? "Unknown error"
                        continuation.resume(throwing: WikiError.cliFailed(errStr))
                    } else {
                        continuation.resume(returning: output)
                    }
                } catch {
                    continuation.resume(throwing: error)
                }
            }
        }
    }

    private func extractTitle(from content: String) -> String? {
        for line in content.split(separator: "\n") {
            let trimmed = line.trimmingCharacters(in: .whitespaces)
            if trimmed.hasPrefix("title:") {
                return trimmed.replacingOccurrences(of: "title:", with: "")
                    .trimmingCharacters(in: .whitespaces)
                    .trimmingCharacters(in: CharacterSet(charactersIn: "\"'"))
            }
        }
        return nil
    }
}

// MARK: - Models

struct WikiPageLocal: Identifiable {
    let id = UUID()
    let url: URL
    let title: String
    let type: String
    let relativePath: String
}

struct QueryResponse {
    let answer: String
    let sourcesUsed: [String]
}

struct IngestResult {
    let filename: String
    let pagesCreated: Int
}

enum WikiError: LocalizedError {
    case cliFailed(String)

    var errorDescription: String? {
        switch self {
        case .cliFailed(let msg): "Claude CLI error: \(msg)"
        }
    }
}
