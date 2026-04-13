import SwiftUI

struct MessageBubble: View {
    let message: ChatMessage

    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            if message.role == .user {
                Spacer(minLength: 80)
            }

            VStack(alignment: message.role == .user ? .trailing : .leading, spacing: 8) {
                // Role indicator
                HStack(spacing: 6) {
                    Image(systemName: roleIcon)
                        .font(.caption)
                        .foregroundStyle(roleColor)
                    Text(roleLabel)
                        .font(.caption.weight(.medium))
                        .foregroundStyle(.secondary)
                    Text(message.timestamp, style: .time)
                        .font(.caption2)
                        .foregroundStyle(.tertiary)
                }

                // Message content
                if message.isStreaming {
                    streamingIndicator
                } else {
                    messageContent
                }

                // Source cards for assistant messages
                if let result = message.queryResult, !result.sources.isEmpty {
                    sourcesSection(result.sources)
                }

                // Cost info
                if let result = message.queryResult {
                    costInfo(result)
                }
            }
            .padding(14)
            .background(bubbleBackground, in: RoundedRectangle(cornerRadius: 12))

            if message.role != .user {
                Spacer(minLength: 80)
            }
        }
    }

    // MARK: - Subviews

    private var streamingIndicator: some View {
        HStack(spacing: 4) {
            ForEach(0..<3) { i in
                Circle()
                    .fill(.secondary)
                    .frame(width: 6, height: 6)
                    .opacity(0.4)
                    .animation(
                        .easeInOut(duration: 0.6)
                        .repeatForever()
                        .delay(Double(i) * 0.2),
                        value: true
                    )
            }
        }
        .padding(.vertical, 4)
    }

    @ViewBuilder
    private var messageContent: some View {
        if message.role == .system {
            Label(message.content, systemImage: "info.circle")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        } else {
            Text(MarkdownParser.parse(message.content))
                .font(.body)
                .textSelection(.enabled)
                .lineSpacing(4)
        }
    }

    private func sourcesSection(_ sources: [QuerySource]) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text("Sources")
                .font(.caption.weight(.semibold))
                .foregroundStyle(.secondary)

            ForEach(sources.prefix(5)) { source in
                SourceCard(source: source)
            }
        }
    }

    private func costInfo(_ result: QueryResult) -> some View {
        HStack(spacing: 12) {
            Label(result.tier.displayName, systemImage: result.tier.iconName)
                .font(.caption2)
                .foregroundStyle(.secondary)

            if let meta = result.metadata, let time = meta.processingTimeMs {
                Label("\(time)ms", systemImage: "clock")
                    .font(.caption2)
                    .foregroundStyle(.secondary)
            }

            CostDisplay(cost: result.cost.estimatedCostUSD, compact: true)
        }
    }

    // MARK: - Styling

    private var roleIcon: String {
        switch message.role {
        case .user: return "person.fill"
        case .assistant: return "brain.head.profile"
        case .system: return "info.circle"
        }
    }

    private var roleLabel: String {
        switch message.role {
        case .user: return "You"
        case .assistant: return "WikiBase"
        case .system: return "System"
        }
    }

    private var roleColor: Color {
        switch message.role {
        case .user: return .blue
        case .assistant: return .purple
        case .system: return .secondary
        }
    }

    private var bubbleBackground: some ShapeStyle {
        switch message.role {
        case .user:
            return AnyShapeStyle(Color.accentColor.opacity(0.1))
        case .assistant:
            return AnyShapeStyle(Color(nsColor: .controlBackgroundColor))
        case .system:
            return AnyShapeStyle(Color(nsColor: .windowBackgroundColor).opacity(0.5))
        }
    }
}
