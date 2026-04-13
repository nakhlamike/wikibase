import SwiftUI

struct PageView: View {
    let page: WikiPage
    @Bindable var viewModel: WikiViewModel
    @State private var fullPage: WikiPage?
    @State private var isLoading = true

    var displayPage: WikiPage {
        fullPage ?? page
    }

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 20) {
                // Header
                pageHeader

                Divider()

                // Content
                if let content = displayPage.content, !content.isEmpty {
                    MarkdownContentView(content: content)
                        .padding(.horizontal)
                } else if isLoading {
                    HStack {
                        ProgressView()
                        Text("Loading content...")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                    }
                    .frame(maxWidth: .infinity)
                    .padding()
                } else {
                    ContentUnavailableView(
                        "No Content",
                        systemImage: "doc.text",
                        description: Text("This page has no content yet.")
                    )
                }

                // Tags
                if !displayPage.tags.isEmpty {
                    tagsSection
                }

                // Sources
                if !displayPage.sources.isEmpty {
                    sourcesSection
                }

                // See Also
                if !displayPage.seeAlso.isEmpty {
                    seeAlsoSection
                }

                // Metadata footer
                metadataFooter
            }
            .padding(.bottom, 32)
        }
        .navigationTitle(displayPage.title)
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                Menu {
                    if let content = displayPage.content {
                        ShareLink(item: content) {
                            Label("Share Content", systemImage: "square.and.arrow.up")
                        }
                    }

                    Button {
                        // Copy title
                        UIPasteboard.general.string = displayPage.title
                        UINotificationFeedbackGenerator().notificationOccurred(.success)
                    } label: {
                        Label("Copy Title", systemImage: "doc.on.doc")
                    }
                } label: {
                    Image(systemName: "ellipsis.circle")
                }
            }
        }
        .task {
            fullPage = await viewModel.loadPageDetail(id: page.id)
            isLoading = false
        }
    }

    // MARK: - Header

    private var pageHeader: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 8) {
                Image(systemName: displayPage.type.iconName)
                    .font(.caption)
                    .foregroundStyle(typeColor)
                    .frame(width: 28, height: 28)
                    .background(typeColor.opacity(0.12))
                    .clipShape(RoundedRectangle(cornerRadius: 7))

                Text(displayPage.type.displayName)
                    .font(.subheadline.weight(.medium))
                    .foregroundStyle(typeColor)

                Spacer()

                if let wordCount = displayPage.wordCount {
                    HStack(spacing: 3) {
                        Image(systemName: "text.word.spacing")
                        Text("\(wordCount) words")
                    }
                    .font(.caption2)
                    .foregroundStyle(.tertiary)
                }
            }

            Text(displayPage.title)
                .font(.title2.bold())
        }
        .padding(.horizontal)
        .padding(.top, 8)
    }

    // MARK: - Sections

    private var tagsSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label("Tags", systemImage: "tag")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(.secondary)

            CompactTagRow(tags: displayPage.tags, maxDisplayed: 20)
        }
        .padding(.horizontal)
    }

    private var sourcesSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label("Sources", systemImage: "link")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(.secondary)

            ForEach(displayPage.sources, id: \.self) { source in
                HStack(spacing: 6) {
                    Image(systemName: "doc.text")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                    Text(source.replacingOccurrences(of: ".md", with: ""))
                        .font(.subheadline)
                        .foregroundStyle(Color.accentColor)
                }
            }
        }
        .padding(.horizontal)
    }

    private var seeAlsoSection: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label("See Also", systemImage: "arrow.triangle.branch")
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(.secondary)

            ForEach(displayPage.seeAlso, id: \.self) { link in
                HStack(spacing: 6) {
                    Image(systemName: "arrow.right.circle")
                        .font(.caption)
                        .foregroundStyle(Color.accentColor)
                    Text(link)
                        .font(.subheadline)
                        .foregroundStyle(Color.accentColor)
                }
            }
        }
        .padding(.horizontal)
    }

    private var metadataFooter: some View {
        VStack(alignment: .leading, spacing: 4) {
            Divider()
            HStack {
                if let created = displayPage.createdAt {
                    Label("Created \(created.formatted(date: .abbreviated, time: .omitted))", systemImage: "calendar")
                }
                Spacer()
                if let updated = displayPage.updatedAt {
                    Label("Updated \(updated.formatted(date: .abbreviated, time: .omitted))", systemImage: "clock")
                }
            }
            .font(.caption2)
            .foregroundStyle(.tertiary)
        }
        .padding(.horizontal)
        .padding(.top, 8)
    }

    private var typeColor: Color {
        switch displayPage.type {
        case .source: .blue
        case .entity: .purple
        case .concept: .orange
        case .analysis: .green
        case .synthesis: .pink
        }
    }
}

// MARK: - Markdown Content

struct MarkdownContentView: View {
    let content: String

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            ForEach(Array(contentBlocks.enumerated()), id: \.offset) { _, block in
                switch block {
                case .heading(let level, let text):
                    headingView(level: level, text: text)
                case .paragraph(let text):
                    formattedText(text)
                case .callout(let type, let title, let body):
                    calloutView(type: type, title: title, body: body)
                case .bulletList(let items):
                    bulletListView(items)
                case .divider:
                    Divider()
                }
            }
        }
    }

    private func headingView(level: Int, text: String) -> some View {
        Text(text)
            .font(level == 1 ? .title3.bold() : level == 2 ? .headline : .subheadline.weight(.semibold))
            .padding(.top, level == 1 ? 8 : 4)
    }

    private func formattedText(_ text: String) -> some View {
        let cleaned = text
            .replacingOccurrences(of: #"\[\[([^\]]+)\]\]"#, with: "$1", options: .regularExpression)

        return Group {
            if let attributed = try? AttributedString(
                markdown: cleaned,
                options: .init(interpretedSyntax: .inlineOnlyPreservingWhitespace)
            ) {
                Text(attributed)
                    .font(.body)
            } else {
                Text(cleaned)
                    .font(.body)
            }
        }
    }

    private func calloutView(type: String, title: String, body: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: calloutIcon(type))
                .foregroundStyle(calloutColor(type))
                .frame(width: 20)

            VStack(alignment: .leading, spacing: 4) {
                Text(title)
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(calloutColor(type))

                if !body.isEmpty {
                    Text(body)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
        }
        .padding(12)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(calloutColor(type).opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }

    private func bulletListView(_ items: [String]) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            ForEach(items, id: \.self) { item in
                HStack(alignment: .top, spacing: 8) {
                    Circle()
                        .fill(.secondary)
                        .frame(width: 5, height: 5)
                        .offset(y: 6)

                    formattedText(item)
                }
            }
        }
    }

    private func calloutIcon(_ type: String) -> String {
        switch type.lowercased() {
        case "warning": "exclamationmark.triangle.fill"
        case "info": "info.circle.fill"
        case "tip": "lightbulb.fill"
        case "question": "questionmark.circle.fill"
        default: "info.circle.fill"
        }
    }

    private func calloutColor(_ type: String) -> Color {
        switch type.lowercased() {
        case "warning": .orange
        case "info": .blue
        case "tip": .green
        case "question": .purple
        default: .blue
        }
    }

    // MARK: - Parser

    enum ContentBlock {
        case heading(level: Int, text: String)
        case paragraph(text: String)
        case callout(type: String, title: String, body: String)
        case bulletList(items: [String])
        case divider
    }

    var contentBlocks: [ContentBlock] {
        var blocks: [ContentBlock] = []
        var currentBullets: [String] = []
        var inCallout = false
        var calloutType = ""
        var calloutTitle = ""
        var calloutBody = ""

        let cleanedContent = content
            .replacingOccurrences(of: #"---[\s\S]*?---\n?"#, with: "", options: .regularExpression)
            .trimmingCharacters(in: .whitespacesAndNewlines)

        let lines = cleanedContent.components(separatedBy: "\n")

        func flushBullets() {
            if !currentBullets.isEmpty {
                blocks.append(.bulletList(items: currentBullets))
                currentBullets = []
            }
        }

        func flushCallout() {
            if inCallout {
                blocks.append(.callout(type: calloutType, title: calloutTitle, body: calloutBody.trimmingCharacters(in: .whitespacesAndNewlines)))
                inCallout = false
                calloutType = ""
                calloutTitle = ""
                calloutBody = ""
            }
        }

        for line in lines {
            let trimmed = line.trimmingCharacters(in: .whitespaces)

            // Callout continuation
            if inCallout {
                if trimmed.hasPrefix("> ") {
                    let content = String(trimmed.dropFirst(2))
                    calloutBody += (calloutBody.isEmpty ? "" : " ") + content
                    continue
                } else {
                    flushCallout()
                }
            }

            // Callout start
            if trimmed.hasPrefix("> [!") {
                flushBullets()
                if let match = trimmed.range(of: #">\s*\[!(\w+)\]\s*(.*)"#, options: .regularExpression) {
                    let fullMatch = String(trimmed[match])
                    let pattern = #">\s*\[!(\w+)\]\s*(.*)"#
                    if let regex = try? NSRegularExpression(pattern: pattern),
                       let result = regex.firstMatch(in: fullMatch, range: NSRange(fullMatch.startIndex..., in: fullMatch)) {
                        calloutType = String(fullMatch[Range(result.range(at: 1), in: fullMatch)!])
                        calloutTitle = String(fullMatch[Range(result.range(at: 2), in: fullMatch)!])
                    }
                }
                inCallout = true
                continue
            }

            // Headings
            if trimmed.hasPrefix("# ") {
                flushBullets()
                blocks.append(.heading(level: 1, text: String(trimmed.dropFirst(2))))
                continue
            }
            if trimmed.hasPrefix("## ") {
                flushBullets()
                blocks.append(.heading(level: 2, text: String(trimmed.dropFirst(3))))
                continue
            }
            if trimmed.hasPrefix("### ") {
                flushBullets()
                blocks.append(.heading(level: 3, text: String(trimmed.dropFirst(4))))
                continue
            }

            // Divider
            if trimmed == "---" || trimmed == "***" || trimmed == "___" {
                flushBullets()
                blocks.append(.divider)
                continue
            }

            // Bullets
            if trimmed.hasPrefix("- ") || trimmed.hasPrefix("* ") {
                currentBullets.append(String(trimmed.dropFirst(2)))
                continue
            }

            // Empty line
            if trimmed.isEmpty {
                flushBullets()
                continue
            }

            // Regular paragraph
            flushBullets()
            blocks.append(.paragraph(text: trimmed))
        }

        flushBullets()
        flushCallout()

        return blocks
    }
}
