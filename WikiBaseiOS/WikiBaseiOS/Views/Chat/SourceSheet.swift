import SwiftUI

struct SourceSheet: View {
    let sources: [QuerySource]
    @Environment(\.dismiss) private var dismiss

    var body: some View {
        NavigationStack {
            List {
                ForEach(sources) { source in
                    SourceRow(source: source)
                }
            }
            .listStyle(.insetGrouped)
            .navigationTitle("Sources")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button("Done") {
                        dismiss()
                    }
                    .fontWeight(.semibold)
                }
            }
        }
        .presentationDetents([.medium, .large])
        .presentationDragIndicator(.visible)
    }
}

struct SourceRow: View {
    let source: QuerySource

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack(spacing: 8) {
                if let pageType = source.pageType {
                    Image(systemName: pageType.iconName)
                        .font(.caption)
                        .foregroundStyle(typeColor(pageType))
                        .frame(width: 24, height: 24)
                        .background(typeColor(pageType).opacity(0.12))
                        .clipShape(RoundedRectangle(cornerRadius: 6))
                }

                Text(source.pageTitle)
                    .font(.subheadline.weight(.semibold))
                    .lineLimit(2)

                Spacer()

                if let score = source.relevanceScore {
                    RelevanceBadge(score: score)
                }
            }

            if let excerpt = source.excerpt, !excerpt.isEmpty {
                Text(excerpt)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(3)
            }

            if let pageType = source.pageType {
                Text(pageType.displayName)
                    .font(.caption2.weight(.medium))
                    .foregroundStyle(typeColor(pageType))
                    .padding(.horizontal, 8)
                    .padding(.vertical, 2)
                    .background(typeColor(pageType).opacity(0.1))
                    .clipShape(Capsule())
            }
        }
        .padding(.vertical, 4)
    }

    private func typeColor(_ type: PageType) -> Color {
        switch type {
        case .source: .blue
        case .entity: .purple
        case .concept: .orange
        case .analysis: .green
        case .synthesis: .pink
        }
    }
}

struct RelevanceBadge: View {
    let score: Double

    var body: some View {
        Text("\(Int(score * 100))%")
            .font(.caption2.weight(.bold).monospacedDigit())
            .foregroundStyle(color)
            .padding(.horizontal, 6)
            .padding(.vertical, 2)
            .background(color.opacity(0.12))
            .clipShape(Capsule())
    }

    private var color: Color {
        if score >= 0.8 { return .green }
        if score >= 0.5 { return .orange }
        return .red
    }
}
