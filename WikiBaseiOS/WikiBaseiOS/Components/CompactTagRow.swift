import SwiftUI

struct CompactTagRow: View {
    let tags: [String]
    var maxDisplayed: Int = 5

    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 6) {
                ForEach(Array(tags.prefix(maxDisplayed)), id: \.self) { tag in
                    TagPill(tag: tag)
                }

                if tags.count > maxDisplayed {
                    Text("+\(tags.count - maxDisplayed)")
                        .font(.caption2.weight(.medium))
                        .foregroundStyle(.tertiary)
                        .padding(.horizontal, 6)
                        .padding(.vertical, 3)
                        .background(Color(.quaternarySystemFill))
                        .clipShape(Capsule())
                }
            }
        }
    }
}

struct TagPill: View {
    let tag: String
    var isSelected: Bool = false
    var onTap: (() -> Void)?

    var body: some View {
        Button {
            onTap?()
        } label: {
            HStack(spacing: 3) {
                Image(systemName: "number")
                    .font(.system(size: 8, weight: .bold))
                Text(tag)
                    .font(.caption2.weight(.medium))
            }
            .padding(.horizontal, 8)
            .padding(.vertical, 4)
            .background(
                isSelected
                    ? Color.accentColor.opacity(0.15)
                    : Color(.tertiarySystemFill)
            )
            .foregroundStyle(
                isSelected ? Color.accentColor : Color.secondary
            )
            .clipShape(Capsule())
        }
        .buttonStyle(.plain)
        .disabled(onTap == nil)
    }
}
