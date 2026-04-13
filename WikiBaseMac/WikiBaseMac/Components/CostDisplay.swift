import SwiftUI

struct CostDisplay: View {
    let cost: Double
    var compact: Bool = false

    var body: some View {
        if compact {
            compactView
        } else {
            standardView
        }
    }

    private var standardView: some View {
        HStack(spacing: 4) {
            Image(systemName: "dollarsign.circle")
                .foregroundStyle(.teal)
            Text(formattedCost)
                .font(.subheadline.monospaced())
                .foregroundStyle(.secondary)
        }
        .padding(.horizontal, 8)
        .padding(.vertical, 4)
        .background(Color.teal.opacity(0.08), in: Capsule())
    }

    private var compactView: some View {
        Text(formattedCost)
            .font(.caption2.monospaced())
            .foregroundStyle(.teal)
    }

    private var formattedCost: String {
        if cost < 0.01 {
            return "$\(String(format: "%.4f", cost))"
        } else if cost < 1.0 {
            return "$\(String(format: "%.3f", cost))"
        } else {
            return "$\(String(format: "%.2f", cost))"
        }
    }
}

// MARK: - Token Display

struct TokenDisplay: View {
    let inputTokens: Int
    let outputTokens: Int

    var body: some View {
        HStack(spacing: 8) {
            HStack(spacing: 3) {
                Image(systemName: "arrow.right")
                    .font(.caption2)
                Text(formatTokens(inputTokens))
                    .font(.caption2.monospaced())
            }
            .foregroundStyle(.blue)

            HStack(spacing: 3) {
                Image(systemName: "arrow.left")
                    .font(.caption2)
                Text(formatTokens(outputTokens))
                    .font(.caption2.monospaced())
            }
            .foregroundStyle(.green)
        }
    }

    private func formatTokens(_ count: Int) -> String {
        if count >= 1000 {
            return String(format: "%.1fK", Double(count) / 1000)
        }
        return "\(count)"
    }
}

// MARK: - Previews

#Preview("Cost Displays") {
    VStack(spacing: 12) {
        CostDisplay(cost: 0.0003)
        CostDisplay(cost: 0.0523)
        CostDisplay(cost: 1.25)
        CostDisplay(cost: 0.0003, compact: true)
        TokenDisplay(inputTokens: 1500, outputTokens: 800)
    }
    .padding()
}
