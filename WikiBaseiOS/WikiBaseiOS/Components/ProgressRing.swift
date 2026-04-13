import SwiftUI

struct ProgressRing: View {
    let progress: Double
    var size: CGFloat = 32
    var lineWidth: CGFloat? = nil
    var trackColor: Color = Color(.tertiarySystemFill)
    var progressColor: Color = .accentColor

    private var effectiveLineWidth: CGFloat {
        lineWidth ?? max(2, size / 10)
    }

    var body: some View {
        ZStack {
            // Track
            Circle()
                .stroke(trackColor, lineWidth: effectiveLineWidth)

            // Progress
            Circle()
                .trim(from: 0, to: clampedProgress)
                .stroke(
                    progressColor,
                    style: StrokeStyle(
                        lineWidth: effectiveLineWidth,
                        lineCap: .round
                    )
                )
                .rotationEffect(.degrees(-90))
                .animation(.easeInOut(duration: 0.3), value: progress)

            // Percentage text (only for larger rings)
            if size >= 40 {
                Text("\(Int(clampedProgress * 100))")
                    .font(.system(size: size / 4, weight: .semibold, design: .rounded).monospacedDigit())
                    .foregroundStyle(.primary)
            }
        }
        .frame(width: size, height: size)
    }

    private var clampedProgress: Double {
        min(max(progress, 0), 1)
    }
}

// MARK: - Indeterminate Spinner

struct IndeterminateRing: View {
    var size: CGFloat = 24
    var lineWidth: CGFloat = 2.5
    var color: Color = .accentColor

    @State private var isAnimating = false

    var body: some View {
        Circle()
            .trim(from: 0.1, to: 0.7)
            .stroke(
                color,
                style: StrokeStyle(lineWidth: lineWidth, lineCap: .round)
            )
            .frame(width: size, height: size)
            .rotationEffect(.degrees(isAnimating ? 360 : 0))
            .animation(
                .linear(duration: 0.8)
                .repeatForever(autoreverses: false),
                value: isAnimating
            )
            .onAppear {
                isAnimating = true
            }
    }
}

#Preview {
    VStack(spacing: 24) {
        HStack(spacing: 20) {
            ProgressRing(progress: 0.0, size: 24)
            ProgressRing(progress: 0.25, size: 32)
            ProgressRing(progress: 0.5, size: 40)
            ProgressRing(progress: 0.75, size: 50)
            ProgressRing(progress: 1.0, size: 60)
        }

        HStack(spacing: 20) {
            ProgressRing(progress: 0.6, size: 48, progressColor: .green)
            ProgressRing(progress: 0.3, size: 48, progressColor: .orange)
            ProgressRing(progress: 0.8, size: 48, progressColor: .purple)
        }

        IndeterminateRing(size: 32)
    }
    .padding()
}
