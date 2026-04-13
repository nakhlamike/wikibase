import SwiftUI

struct StatusBadge: View {
    let status: DocumentStatus
    var showLabel: Bool = true

    var body: some View {
        HStack(spacing: 4) {
            Image(systemName: status.iconName)
                .font(.caption)

            if showLabel {
                Text(status.displayName)
                    .font(.caption)
            }
        }
        .foregroundStyle(statusColor)
        .padding(.horizontal, showLabel ? 8 : 4)
        .padding(.vertical, 3)
        .background(statusColor.opacity(0.1), in: Capsule())
    }

    private var statusColor: Color {
        switch status {
        case .pending: return .secondary
        case .uploading: return .blue
        case .processing: return .orange
        case .ingesting: return .purple
        case .completed: return .green
        case .failed: return .red
        case .archived: return .gray
        }
    }
}

// MARK: - Generic Status Badge

struct GenericStatusBadge: View {
    let label: String
    let icon: String
    let color: Color

    var body: some View {
        HStack(spacing: 4) {
            Image(systemName: icon)
                .font(.caption)
            Text(label)
                .font(.caption)
        }
        .foregroundStyle(color)
        .padding(.horizontal, 8)
        .padding(.vertical, 3)
        .background(color.opacity(0.1), in: Capsule())
    }
}

// MARK: - Previews

#Preview("Status Badges") {
    VStack(spacing: 8) {
        ForEach(DocumentStatus.allCases, id: \.self) { status in
            StatusBadge(status: status)
        }
    }
    .padding()
}
