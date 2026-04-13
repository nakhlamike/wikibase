import SwiftUI

struct TagPill: View {
    let text: String
    var color: Color = .secondary
    var size: PillSize = .regular

    enum PillSize {
        case small
        case regular

        var font: Font {
            switch self {
            case .small: return .caption2
            case .regular: return .caption
            }
        }

        var paddingH: CGFloat {
            switch self {
            case .small: return 5
            case .regular: return 8
            }
        }

        var paddingV: CGFloat {
            switch self {
            case .small: return 1
            case .regular: return 3
            }
        }
    }

    var body: some View {
        Text(text)
            .font(size.font.weight(.medium))
            .foregroundStyle(color)
            .padding(.horizontal, size.paddingH)
            .padding(.vertical, size.paddingV)
            .background(color.opacity(0.12), in: Capsule())
    }
}

// MARK: - Previews

#Preview("Tag Pills") {
    HStack(spacing: 8) {
        TagPill(text: "machine-learning", color: .purple)
        TagPill(text: "deep-learning", color: .blue)
        TagPill(text: "NLP", color: .green)
        TagPill(text: "paper", color: .orange, size: .small)
    }
    .padding()
}
