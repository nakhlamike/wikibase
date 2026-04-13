import SwiftUI

struct MarkdownRenderer: View {
    let content: String
    var onWikilinkTap: ((String) -> Void)?

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            let blocks = parseBlocks(content)
            ForEach(Array(blocks.enumerated()), id: \.offset) { _, block in
                renderBlock(block)
            }
        }
    }

    // MARK: - Block Parsing

    private enum MarkdownBlock {
        case heading(level: Int, text: String)
        case paragraph(text: String)
        case bulletList(items: [String])
        case numberedList(items: [String])
        case codeBlock(language: String?, code: String)
        case blockquote(text: String)
        case callout(type: String, title: String, body: String)
        case divider
    }

    private func parseBlocks(_ markdown: String) -> [MarkdownBlock] {
        var blocks: [MarkdownBlock] = []
        let lines = markdown.components(separatedBy: "\n")
        var i = 0

        while i < lines.count {
            let line = lines[i]
            let trimmed = line.trimmingCharacters(in: .whitespaces)

            // Empty line
            if trimmed.isEmpty {
                i += 1
                continue
            }

            // Divider
            if trimmed.allSatisfy({ $0 == "-" || $0 == "*" || $0 == "_" }) && trimmed.count >= 3 {
                blocks.append(.divider)
                i += 1
                continue
            }

            // Heading
            if let headingMatch = trimmed.prefixMatch(of: /^(#{1,6})\s+(.+)/) {
                let level = headingMatch.output.1.count
                let text = String(headingMatch.output.2)
                blocks.append(.heading(level: level, text: text))
                i += 1
                continue
            }

            // Code block
            if trimmed.hasPrefix("```") {
                let language = trimmed.count > 3 ? String(trimmed.dropFirst(3)) : nil
                var code = ""
                i += 1
                while i < lines.count && !lines[i].trimmingCharacters(in: .whitespaces).hasPrefix("```") {
                    code += (code.isEmpty ? "" : "\n") + lines[i]
                    i += 1
                }
                blocks.append(.codeBlock(language: language, code: code))
                i += 1
                continue
            }

            // Callout (Obsidian-style)
            if trimmed.hasPrefix("> [!") {
                if let calloutMatch = trimmed.prefixMatch(of: /^>\s*\[!(\w+)\]\s*(.*)/) {
                    let type = String(calloutMatch.output.1)
                    let title = String(calloutMatch.output.2)
                    var body = ""
                    i += 1
                    while i < lines.count && lines[i].hasPrefix(">") {
                        let bodyLine = String(lines[i].dropFirst().trimmingCharacters(in: .init(charactersIn: " ")))
                        body += (body.isEmpty ? "" : "\n") + bodyLine
                        i += 1
                    }
                    blocks.append(.callout(type: type.lowercased(), title: title, body: body))
                    continue
                }
            }

            // Blockquote
            if trimmed.hasPrefix(">") {
                var quoteText = ""
                while i < lines.count && lines[i].trimmingCharacters(in: .whitespaces).hasPrefix(">") {
                    let cleaned = lines[i].trimmingCharacters(in: .whitespaces)
                        .dropFirst()
                        .trimmingCharacters(in: .init(charactersIn: " "))
                    quoteText += (quoteText.isEmpty ? "" : "\n") + cleaned
                    i += 1
                }
                blocks.append(.blockquote(text: quoteText))
                continue
            }

            // Bullet list
            if trimmed.hasPrefix("- ") || trimmed.hasPrefix("* ") {
                var items: [String] = []
                while i < lines.count {
                    let listLine = lines[i].trimmingCharacters(in: .whitespaces)
                    if listLine.hasPrefix("- ") || listLine.hasPrefix("* ") {
                        items.append(String(listLine.dropFirst(2)))
                    } else if listLine.isEmpty {
                        break
                    } else {
                        break
                    }
                    i += 1
                }
                blocks.append(.bulletList(items: items))
                continue
            }

            // Numbered list
            if trimmed.prefixMatch(of: /^\d+\.\s/) != nil {
                var items: [String] = []
                while i < lines.count {
                    let listLine = lines[i].trimmingCharacters(in: .whitespaces)
                    if let match = listLine.prefixMatch(of: /^\d+\.\s+(.+)/) {
                        items.append(String(match.output.1))
                    } else if listLine.isEmpty {
                        break
                    } else {
                        break
                    }
                    i += 1
                }
                blocks.append(.numberedList(items: items))
                continue
            }

            // Regular paragraph
            var paraText = trimmed
            i += 1
            while i < lines.count {
                let nextLine = lines[i].trimmingCharacters(in: .whitespaces)
                if nextLine.isEmpty || nextLine.hasPrefix("#") || nextLine.hasPrefix("```")
                    || nextLine.hasPrefix(">") || nextLine.hasPrefix("- ") || nextLine.hasPrefix("* ")
                    || nextLine.prefixMatch(of: /^\d+\.\s/) != nil {
                    break
                }
                paraText += " " + nextLine
                i += 1
            }
            blocks.append(.paragraph(text: paraText))
        }

        return blocks
    }

    // MARK: - Block Rendering

    @ViewBuilder
    private func renderBlock(_ block: MarkdownBlock) -> some View {
        switch block {
        case .heading(let level, let text):
            renderHeading(level: level, text: text)
        case .paragraph(let text):
            renderInlineText(text)
                .font(.body)
                .lineSpacing(4)
        case .bulletList(let items):
            VStack(alignment: .leading, spacing: 6) {
                ForEach(Array(items.enumerated()), id: \.offset) { _, item in
                    HStack(alignment: .top, spacing: 8) {
                        Text("\u{2022}")
                            .foregroundStyle(.secondary)
                        renderInlineText(item)
                    }
                }
            }
            .font(.body)
        case .numberedList(let items):
            VStack(alignment: .leading, spacing: 6) {
                ForEach(Array(items.enumerated()), id: \.offset) { index, item in
                    HStack(alignment: .top, spacing: 8) {
                        Text("\(index + 1).")
                            .foregroundStyle(.secondary)
                            .frame(width: 24, alignment: .trailing)
                        renderInlineText(item)
                    }
                }
            }
            .font(.body)
        case .codeBlock(let language, let code):
            renderCodeBlock(language: language, code: code)
        case .blockquote(let text):
            HStack(spacing: 0) {
                Rectangle()
                    .fill(Color.secondary.opacity(0.3))
                    .frame(width: 3)
                renderInlineText(text)
                    .font(.body.italic())
                    .foregroundStyle(.secondary)
                    .padding(.leading, 12)
            }
            .padding(.vertical, 4)
        case .callout(let type, let title, let body):
            renderCallout(type: type, title: title, body: body)
        case .divider:
            Divider()
                .padding(.vertical, 8)
        }
    }

    private func renderHeading(level: Int, text: String) -> some View {
        renderInlineText(text)
            .font(headingFont(level))
            .padding(.top, level <= 2 ? 12 : 8)
            .padding(.bottom, 4)
    }

    private func headingFont(_ level: Int) -> Font {
        switch level {
        case 1: return .title.bold()
        case 2: return .title2.bold()
        case 3: return .title3.bold()
        case 4: return .headline
        case 5: return .subheadline.bold()
        default: return .subheadline
        }
    }

    private func renderCodeBlock(language: String?, code: String) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            if let language {
                Text(language)
                    .font(.caption.monospaced())
                    .foregroundStyle(.secondary)
                    .padding(.horizontal, 12)
                    .padding(.vertical, 4)
                    .background(Color(nsColor: .windowBackgroundColor))
            }
            ScrollView(.horizontal, showsIndicators: false) {
                Text(code)
                    .font(.body.monospaced())
                    .textSelection(.enabled)
                    .padding(12)
            }
        }
        .background(Color(nsColor: .textBackgroundColor).opacity(0.5))
        .clipShape(RoundedRectangle(cornerRadius: 8))
        .overlay(
            RoundedRectangle(cornerRadius: 8)
                .stroke(Color.primary.opacity(0.08), lineWidth: 1)
        )
    }

    private func renderCallout(type: String, title: String, body: String) -> some View {
        let (icon, color) = calloutStyle(type)
        return HStack(alignment: .top, spacing: 12) {
            Image(systemName: icon)
                .foregroundStyle(color)
                .font(.title3)

            VStack(alignment: .leading, spacing: 4) {
                if !title.isEmpty {
                    Text(title)
                        .font(.subheadline.bold())
                }
                if !body.isEmpty {
                    renderInlineText(body)
                        .font(.subheadline)
                }
            }
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(color.opacity(0.08), in: RoundedRectangle(cornerRadius: 8))
        .overlay(
            RoundedRectangle(cornerRadius: 8)
                .stroke(color.opacity(0.2), lineWidth: 1)
        )
    }

    private func calloutStyle(_ type: String) -> (String, Color) {
        switch type {
        case "warning": return ("exclamationmark.triangle.fill", .orange)
        case "info": return ("info.circle.fill", .blue)
        case "tip": return ("lightbulb.fill", .green)
        case "question": return ("questionmark.circle.fill", .purple)
        case "error", "danger": return ("xmark.circle.fill", .red)
        default: return ("info.circle.fill", .secondary)
        }
    }

    // MARK: - Inline Text

    private func renderInlineText(_ text: String) -> Text {
        var result = Text("")
        var remaining = text[text.startIndex...]

        while !remaining.isEmpty {
            // Check for wikilink [[...]]
            if let wlRange = remaining.range(of: "[[") {
                // Add text before wikilink
                let before = remaining[remaining.startIndex..<wlRange.lowerBound]
                result = result + processInlineFormatting(String(before))

                let afterBrackets = remaining[wlRange.upperBound...]
                if let closeRange = afterBrackets.range(of: "]]") {
                    let linkTitle = String(afterBrackets[afterBrackets.startIndex..<closeRange.lowerBound])
                    result = result + Text(linkTitle)
                        .foregroundColor(.accentColor)
                        .underline()
                    remaining = afterBrackets[closeRange.upperBound...]
                } else {
                    result = result + Text(String(remaining))
                    break
                }
            } else {
                result = result + processInlineFormatting(String(remaining))
                break
            }
        }

        return result
    }

    private func processInlineFormatting(_ text: String) -> Text {
        var result = Text("")
        var remaining = text

        // Simple bold/italic processing
        while !remaining.isEmpty {
            if let boldRange = remaining.range(of: "**") {
                let before = String(remaining[remaining.startIndex..<boldRange.lowerBound])
                result = result + Text(before)

                let afterBold = String(remaining[boldRange.upperBound...])
                if let closeRange = afterBold.range(of: "**") {
                    let boldText = String(afterBold[afterBold.startIndex..<closeRange.lowerBound])
                    result = result + Text(boldText).bold()
                    remaining = String(afterBold[closeRange.upperBound...])
                } else {
                    result = result + Text("**" + afterBold)
                    break
                }
            } else if let codeRange = remaining.range(of: "`") {
                let before = String(remaining[remaining.startIndex..<codeRange.lowerBound])
                result = result + Text(before)

                let afterCode = String(remaining[codeRange.upperBound...])
                if let closeRange = afterCode.range(of: "`") {
                    let codeText = String(afterCode[afterCode.startIndex..<closeRange.lowerBound])
                    result = result + Text(codeText)
                        .font(.body.monospaced())
                        .foregroundColor(.secondary)
                    remaining = String(afterCode[closeRange.upperBound...])
                } else {
                    result = result + Text("`" + afterCode)
                    break
                }
            } else {
                result = result + Text(remaining)
                break
            }
        }

        return result
    }
}
