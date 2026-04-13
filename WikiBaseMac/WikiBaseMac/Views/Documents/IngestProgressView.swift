import SwiftUI

struct IngestProgressView: View {
    let job: Job

    private let steps = [
        "Extracting text",
        "Analyzing content",
        "Creating pages",
        "Building links",
        "Updating index",
    ]

    private var currentStepIndex: Int {
        let progress = job.progress
        return min(Int(progress * Double(steps.count)), steps.count - 1)
    }

    var body: some View {
        VStack(spacing: 16) {
            // Header
            HStack {
                Image(systemName: "arrow.triangle.2.circlepath")
                    .font(.title3)
                    .foregroundStyle(.purple)
                    .rotationEffect(.degrees(job.status == .running ? 360 : 0))
                    .animation(
                        job.status == .running
                            ? .linear(duration: 2).repeatForever(autoreverses: false)
                            : .default,
                        value: job.status
                    )

                VStack(alignment: .leading, spacing: 2) {
                    Text("Ingesting Document")
                        .font(.headline)
                    if let message = job.message {
                        Text(message)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }

                Spacer()

                statusIcon
            }

            // Progress bar
            ProgressView(value: job.progress) {
                HStack {
                    Text("\(Int(job.progress * 100))%")
                        .font(.caption.monospaced())
                    Spacer()
                    Text(steps[currentStepIndex])
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }
            .progressViewStyle(.linear)
            .tint(.purple)

            // Steps
            HStack(spacing: 0) {
                ForEach(Array(steps.enumerated()), id: \.offset) { index, step in
                    VStack(spacing: 6) {
                        ZStack {
                            Circle()
                                .fill(stepColor(for: index))
                                .frame(width: 24, height: 24)

                            if index < currentStepIndex {
                                Image(systemName: "checkmark")
                                    .font(.caption2.bold())
                                    .foregroundStyle(.white)
                            } else if index == currentStepIndex && job.status == .running {
                                ProgressView()
                                    .controlSize(.mini)
                            } else {
                                Text("\(index + 1)")
                                    .font(.caption2)
                                    .foregroundStyle(index == currentStepIndex ? .white : .secondary)
                            }
                        }

                        Text(step)
                            .font(.caption2)
                            .foregroundStyle(index <= currentStepIndex ? .primary : .tertiary)
                            .lineLimit(1)
                    }
                    .frame(maxWidth: .infinity)

                    if index < steps.count - 1 {
                        Rectangle()
                            .fill(index < currentStepIndex ? Color.purple : Color.secondary.opacity(0.2))
                            .frame(height: 2)
                            .frame(maxWidth: .infinity)
                            .padding(.bottom, 20)
                    }
                }
            }

            // Result info
            if let result = job.result {
                HStack(spacing: 16) {
                    if let created = result.pagesCreated {
                        Label("\(created) pages created", systemImage: "doc.badge.plus")
                    }
                    if let updated = result.pagesUpdated {
                        Label("\(updated) pages updated", systemImage: "doc.badge.arrow.up")
                    }
                    if let errors = result.errors, !errors.isEmpty {
                        Label("\(errors.count) errors", systemImage: "exclamationmark.triangle")
                            .foregroundStyle(.red)
                    }
                }
                .font(.caption)
                .foregroundStyle(.secondary)
            }
        }
        .padding(16)
        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 12))
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .stroke(Color.purple.opacity(0.2), lineWidth: 1)
        )
    }

    private func stepColor(for index: Int) -> Color {
        if index < currentStepIndex {
            return .purple
        } else if index == currentStepIndex {
            return .purple
        } else {
            return .secondary.opacity(0.2)
        }
    }

    @ViewBuilder
    private var statusIcon: some View {
        switch job.status {
        case .queued:
            Label("Queued", systemImage: "clock")
                .font(.caption)
                .foregroundStyle(.secondary)
        case .running:
            Label("Running", systemImage: "play.circle.fill")
                .font(.caption)
                .foregroundStyle(.purple)
        case .completed:
            Label("Completed", systemImage: "checkmark.circle.fill")
                .font(.caption)
                .foregroundStyle(.green)
        case .failed:
            Label("Failed", systemImage: "xmark.circle.fill")
                .font(.caption)
                .foregroundStyle(.red)
        case .cancelled:
            Label("Cancelled", systemImage: "slash.circle.fill")
                .font(.caption)
                .foregroundStyle(.orange)
        }
    }
}
