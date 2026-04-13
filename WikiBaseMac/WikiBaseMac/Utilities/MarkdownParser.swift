import Foundation
import SwiftUI

/// A utility for converting markdown strings to `AttributedString` for use in SwiftUI `Text` views.
enum MarkdownParser {

    /// Parse a markdown string to a basic `AttributedString`.
    /// Uses Apple's built-in markdown parser with additional wikilink handling.
    static func parse(_ markdown: String) -> AttributedString {
        // First, convert wikilinks to a markdown-compatible format
        let processed = processWikilinks(markdown)

        // Use Apple's built-in markdown parser
        do {
            var attributed = try AttributedString(
                markdown: processed,
                options: AttributedString.MarkdownParsingOptions(
                    interpretedSyntax: .inlineOnlyPreservingWhitespace
                )
            )

            // Style inline code
            for run in attributed.runs {
                if run.inlinePresentationIntent?.contains(.code) == true {
                    let range = run.range
                    attributed[range].font = .body.monospaced()
                    attributed[range].backgroundColor = .secondary.opacity(0.1)
                }
            }

            return attributed
        } catch {
            // Fallback: return plain text
            return AttributedString(markdown)
        }
    }

    /// Convert `[[wikilinks]]` into bold underlined text, since `AttributedString` markdown
    /// does not support arbitrary link schemes.
    private static func processWikilinks(_ text: String) -> String {
        var result = text
        let pattern = /\[\[([^\]]+)\]\]/

        // Replace all wikilinks with bold-formatted text
        while let match = result.firstMatch(of: pattern) {
            let title = String(match.output.1)
            result.replaceSubrange(match.range, with: "**\(title)**")
        }

        return result
    }

    /// Extract wikilink titles from a markdown string.
    static func extractWikilinks(_ markdown: String) -> [String] {
        let pattern = /\[\[([^\]]+)\]\]/
        var links: [String] = []

        var searchRange = markdown.startIndex..<markdown.endIndex
        while let match = markdown[searchRange].firstMatch(of: pattern) {
            links.append(String(match.output.1))
            searchRange = match.range.upperBound..<markdown.endIndex
        }

        return links
    }

    /// Extract tags from frontmatter, if present.
    static func extractFrontmatter(_ markdown: String) -> [String: String] {
        guard markdown.hasPrefix("---") else { return [:] }

        let lines = markdown.components(separatedBy: "\n")
        var frontmatter: [String: String] = [:]
        var inFrontmatter = false

        for line in lines {
            if line.trimmingCharacters(in: .whitespaces) == "---" {
                if inFrontmatter { break }
                inFrontmatter = true
                continue
            }

            if inFrontmatter {
                let parts = line.split(separator: ":", maxSplits: 1)
                if parts.count == 2 {
                    let key = parts[0].trimmingCharacters(in: .whitespaces)
                    let value = parts[1].trimmingCharacters(in: .whitespaces)
                        .trimmingCharacters(in: CharacterSet(charactersIn: "\"'"))
                    frontmatter[key] = value
                }
            }
        }

        return frontmatter
    }

    /// Strip frontmatter from markdown content.
    static func stripFrontmatter(_ markdown: String) -> String {
        guard markdown.hasPrefix("---") else { return markdown }

        let lines = markdown.components(separatedBy: "\n")
        var endIndex = 0
        var foundFirst = false

        for (index, line) in lines.enumerated() {
            if line.trimmingCharacters(in: .whitespaces) == "---" {
                if foundFirst {
                    endIndex = index + 1
                    break
                }
                foundFirst = true
            }
        }

        guard endIndex > 0 else { return markdown }

        return lines.dropFirst(endIndex).joined(separator: "\n")
            .trimmingCharacters(in: .whitespacesAndNewlines)
    }

    /// Convert a plain text string to a simple preview (first N characters, stripped of markdown formatting).
    static func plainTextPreview(_ markdown: String, maxLength: Int = 200) -> String {
        let stripped = stripFrontmatter(markdown)
        var plain = stripped
            .replacingOccurrences(of: /#{1,6}\s+/, with: "")
            .replacingOccurrences(of: /\*\*([^*]+)\*\*/, with: "$1")
            .replacingOccurrences(of: /\*([^*]+)\*/, with: "$1")
            .replacingOccurrences(of: /`([^`]+)`/, with: "$1")
            .replacingOccurrences(of: /\[\[([^\]]+)\]\]/, with: "$1")
            .replacingOccurrences(of: /\[([^\]]+)\]\([^\)]+\)/, with: "$1")

        if plain.count > maxLength {
            plain = String(plain.prefix(maxLength)) + "..."
        }

        return plain
    }
}

// MARK: - String Extension for Regex Replacement

extension String {
    func replacingOccurrences(of pattern: some RegexComponent, with replacement: String) -> String {
        self.replacing(pattern, with: replacement)
    }
}
