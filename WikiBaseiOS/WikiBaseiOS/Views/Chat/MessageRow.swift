import SwiftUI

struct MessageRow: View {
    let message: ChatMessage
    var onShowSources: (() -> Void)?

    var body: some View {
        VStack(alignment: alignment, spacing: 6) {
            // Message bubble
            VStack(alignment: .leading, spacing: 8) {
                if message.isStreaming {
                    HStack(spacing: 8) {
                        ProgressView()
                            .scaleEffect(0.8)
                        Text("Thinking...")
                            .font(.subheadline)
                            .foregroundStyle(.secondary)
                    }
                    .padding(.horizontal, 14)
                    .padding(.vertical, 10)
                } else {
                    Text(formattedContent)
                        .font(.body)
                        .textSelection(.enabled)
                        .padding(.horizontal, 14)
                        .padding(.vertical, 10)
                }
            }
            .background(bubbleBackground)
            .foregroundStyle(bubbleForeground)
            .clipShape(RoundedRectangle(cornerRadius: 18))

            // Source chips (for assistant messages with sources)
            if let sources = message.queryResult?.sources, !sources.isEmpty {
                Button {
                    UIImpactFeedbackGenerator(style: .light).impactOccurred()
                    onShowSources?()
                } label: {
                    HStack(spacing: 4) {
                        Image(systemName: "doc.text.magnifyingglass")
                            .font(.caption2)
                        Text("\(sources.count) source\(sources.count == 1 ? "" : "s")")
                            .font(.caption)
                    }
                    .foregroundStyle(Color.accentColor)
                    .padding(.horizontal, 10)
                    .padding(.vertical, 4)
                    .background(Color.accentColor.opacity(0.1))
                    .clipShape(Capsule())
                }

                // Tier + timing info
                if let result = message.queryResult {
                    HStack(spacing: 8) {
                        HStack(spacing: 3) {
                            Image(systemName: result.tier.iconName)
                            Text(result.tier.displayName)
                        }
                        .font(.caption2)
                        .foregroundStyle(.secondary)

                        if let ms = result.processingTimeMs {
                            Text("\(ms)ms")
                                .font(.caption2)
                                .foregroundStyle(.tertiary)
                        }

                        if let confidence = result.confidence {
                            HStack(spacing: 2) {
                                Image(systemName: "checkmark.seal")
                                Text("\(Int(confidence * 100))%")
                            }
                            .font(.caption2)
                            .foregroundStyle(.secondary)
                        }
                    }
                    .padding(.leading, 4)
                }
            }

            // Timestamp
            if message.role != .system {
                Text(message.timestamp, format: .dateTime.hour().minute())
                    .font(.caption2)
                    .foregroundStyle(.tertiary)
                    .padding(.horizontal, 4)
            }
        }
        .frame(maxWidth: .infinity, alignment: frameAlignment)
        .padding(.leading, message.role == .user ? 48 : 0)
        .padding(.trailing, message.role == .assistant ? 48 : 0)
    }

    // MARK: - Computed

    private var alignment: HorizontalAlignment {
        switch message.role {
        case .user: .trailing
        case .assistant, .system: .leading
        }
    }

    private var frameAlignment: Alignment {
        switch message.role {
        case .user: .trailing
        case .assistant, .system: .leading
        }
    }

    private var bubbleBackground: Color {
        switch message.role {
        case .user: .accentColor
        case .assistant: Color(.secondarySystemBackground)
        case .system: Color(.tertiarySystemBackground)
        }
    }

    private var bubbleForeground: Color {
        switch message.role {
        case .user: .white
        case .assistant, .system: .primary
        }
    }

    private var formattedContent: AttributedString {
        // Convert basic markdown-like formatting
        var text = message.content
        // Replace wikilinks with plain text
        text = text.replacingOccurrences(
            of: #"\[\[([^\]]+)\]\]"#,
            with: "$1",
            options: .regularExpression
        )

        do {
            return try AttributedString(markdown: text, options: .init(interpretedSyntax: .inlineOnlyPreservingWhitespace))
        } catch {
            return AttributedString(text)
        }
    }
}
