import SwiftUI

struct SourceCard: View {
    let source: QuerySource
    @State private var isExpanded = false

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            // Header
            Button {
                withAnimation(.easeInOut(duration: 0.2)) {
                    isExpanded.toggle()
                }
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: source.type.iconName)
                        .font(.caption)
                        .foregroundStyle(typeColor)
                        .frame(width: 16)

                    Text(source.title)
                        .font(.caption.weight(.medium))
                        .lineLimit(1)
                        .foregroundStyle(.primary)

                    Spacer()

                    relevanceBadge

                    Image(systemName: isExpanded ? "chevron.up" : "chevron.down")
                        .font(.caption2)
                        .foregroundStyle(.tertiary)
                }
                .padding(.horizontal, 10)
                .padding(.vertical, 8)
            }
            .buttonStyle(.plain)

            // Expanded content
            if isExpanded {
                Divider()
                    .padding(.horizontal, 10)

                VStack(alignment: .leading, spacing: 6) {
                    Text(source.excerpt)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                        .lineLimit(4)
                        .textSelection(.enabled)

                    HStack(spacing: 8) {
                        TagPill(text: source.type.singularName, color: typeColor)

                        Button {
                            NotificationCenter.default.post(
                                name: .navigateToPage,
                                object: source.pageId
                            )
                        } label: {
                            Label("Open Page", systemImage: "arrow.right.circle")
                                .font(.caption2)
                        }
                        .buttonStyle(.bordered)
                        .controlSize(.mini)
                    }
                }
                .padding(10)
            }
        }
        .background(
            RoundedRectangle(cornerRadius: 8)
                .fill(Color(nsColor: .windowBackgroundColor))
                .shadow(color: .black.opacity(0.05), radius: 2, y: 1)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 8)
                .stroke(Color.primary.opacity(0.06), lineWidth: 1)
        )
    }

    private var relevanceBadge: some View {
        Text("\(Int(source.relevance * 100))%")
            .font(.caption2.weight(.medium))
            .padding(.horizontal, 6)
            .padding(.vertical, 2)
            .background(relevanceColor.opacity(0.15), in: Capsule())
            .foregroundStyle(relevanceColor)
    }

    private var typeColor: Color {
        switch source.type {
        case .source: return .blue
        case .entity: return .green
        case .concept: return .purple
        case .analysis: return .orange
        case .synthesis: return .pink
        }
    }

    private var relevanceColor: Color {
        if source.relevance > 0.8 {
            return .green
        } else if source.relevance > 0.5 {
            return .orange
        } else {
            return .red
        }
    }
}
