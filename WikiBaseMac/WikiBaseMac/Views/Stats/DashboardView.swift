import SwiftUI

struct DashboardView: View {
    let apiClient: APIClient
    let tenantId: String

    @State private var stats: TenantStats?
    @State private var costSummary: CostSummary?
    @State private var isLoading = false
    @State private var error: String?

    var body: some View {
        ScrollView {
            if isLoading {
                ProgressView("Loading dashboard...")
                    .frame(maxWidth: .infinity)
                    .padding(.top, 80)
            } else if let stats {
                VStack(alignment: .leading, spacing: 24) {
                    headerSection
                    metricsGrid(stats)
                    if !stats.pagesByType.isEmpty {
                        pageTypeBreakdown(stats.pagesByType)
                    }
                    if let costs = costSummary {
                        costSection(costs)
                    }
                    if !stats.recentActivity.isEmpty {
                        activitySection(stats.recentActivity)
                    }
                }
                .padding(24)
            } else if let error {
                ContentUnavailableView(
                    "Error Loading Dashboard",
                    systemImage: "exclamationmark.triangle",
                    description: Text(error)
                )
            }
        }
        .background(Color(nsColor: .windowBackgroundColor))
        .task {
            await loadDashboard()
        }
    }

    // MARK: - Header

    private var headerSection: some View {
        HStack {
            VStack(alignment: .leading, spacing: 4) {
                Text("Dashboard")
                    .font(.largeTitle.bold())
                Text("Knowledge base overview and statistics")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
            Spacer()
            Button {
                Task { await loadDashboard() }
            } label: {
                Label("Refresh", systemImage: "arrow.clockwise")
            }
            .buttonStyle(.bordered)
        }
    }

    // MARK: - Metrics Grid

    private func metricsGrid(_ stats: TenantStats) -> some View {
        LazyVGrid(columns: [
            GridItem(.flexible()),
            GridItem(.flexible()),
            GridItem(.flexible()),
            GridItem(.flexible()),
            GridItem(.flexible()),
            GridItem(.flexible()),
        ], spacing: 12) {
            MetricCard(
                title: "Documents",
                value: "\(stats.totalDocuments)",
                icon: "doc.on.doc.fill",
                color: .blue
            )
            MetricCard(
                title: "Wiki Pages",
                value: "\(stats.totalPages)",
                icon: "book.pages.fill",
                color: .green
            )
            MetricCard(
                title: "Total Words",
                value: formatNumber(stats.totalWords),
                icon: "text.word.spacing",
                color: .purple
            )
            MetricCard(
                title: "Cross-Links",
                value: "\(stats.totalLinks)",
                icon: "link",
                color: .orange
            )
            MetricCard(
                title: "Queries",
                value: "\(stats.totalQueries)",
                icon: "bubble.left.and.bubble.right.fill",
                color: .pink
            )
            MetricCard(
                title: "Total Cost",
                value: "$\(String(format: "%.2f", stats.totalCost))",
                icon: "dollarsign.circle.fill",
                color: .teal
            )
        }
    }

    // MARK: - Page Type Breakdown

    private func pageTypeBreakdown(_ breakdown: [String: Int]) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Pages by Type")
                .font(.title3.weight(.semibold))

            HStack(spacing: 12) {
                ForEach(PageType.allCases, id: \.self) { type in
                    let count = breakdown[type.rawValue] ?? 0
                    VStack(spacing: 8) {
                        // Bar
                        let maxCount = breakdown.values.max() ?? 1
                        let heightFraction = CGFloat(count) / CGFloat(max(maxCount, 1))

                        VStack {
                            Spacer()
                            RoundedRectangle(cornerRadius: 4)
                                .fill(pageTypeColor(type).gradient)
                                .frame(height: max(4, heightFraction * 120))
                        }
                        .frame(height: 120)

                        // Label
                        VStack(spacing: 2) {
                            Text("\(count)")
                                .font(.headline.monospaced())
                            Text(type.singularName)
                                .font(.caption2)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .frame(maxWidth: .infinity)
                }
            }
            .padding(16)
            .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 10))
        }
    }

    // MARK: - Cost Section

    private func costSection(_ costs: CostSummary) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                Text("Cost Breakdown")
                    .font(.title3.weight(.semibold))
                Spacer()
                Text("Total: $\(String(format: "%.2f", costs.totalCostUSD))")
                    .font(.subheadline.weight(.medium))
                    .foregroundStyle(.tint)
            }

            if costs.breakdown.isEmpty {
                Text("No cost data available for this period.")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .padding()
            } else {
                HStack(spacing: 12) {
                    ForEach(costs.breakdown) { item in
                        VStack(alignment: .leading, spacing: 6) {
                            Text(item.category.capitalized)
                                .font(.caption.weight(.medium))
                                .foregroundStyle(.secondary)
                            Text("$\(String(format: "%.2f", item.cost))")
                                .font(.title3.monospaced().bold())
                            Text("\(item.count) operations")
                                .font(.caption2)
                                .foregroundStyle(.tertiary)
                        }
                        .padding(12)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 8))
                    }
                }
            }
        }
    }

    // MARK: - Activity Section

    private func activitySection(_ activity: [ActivityEntry]) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Recent Activity")
                .font(.title3.weight(.semibold))

            ForEach(activity.prefix(10)) { entry in
                HStack(spacing: 12) {
                    Image(systemName: activityIcon(entry.action))
                        .foregroundStyle(.secondary)
                        .frame(width: 20)

                    VStack(alignment: .leading, spacing: 2) {
                        Text(entry.details)
                            .font(.subheadline)
                        Text(entry.action)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }

                    Spacer()

                    Text(entry.timestamp, style: .relative)
                        .font(.caption)
                        .foregroundStyle(.tertiary)
                }
                .padding(.vertical, 4)

                if entry.id != activity.prefix(10).last?.id {
                    Divider()
                }
            }
        }
        .padding(16)
        .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 10))
    }

    // MARK: - Helpers

    private func loadDashboard() async {
        isLoading = true
        error = nil
        do {
            async let statsReq = apiClient.getTenantStats(tenantId: tenantId)
            async let costsReq = apiClient.getCostSummary(tenantId: tenantId)
            stats = try await statsReq
            costSummary = try? await costsReq
        } catch {
            self.error = error.localizedDescription
        }
        isLoading = false
    }

    private func formatNumber(_ number: Int) -> String {
        if number >= 1_000_000 {
            return String(format: "%.1fM", Double(number) / 1_000_000)
        } else if number >= 1_000 {
            return String(format: "%.1fK", Double(number) / 1_000)
        }
        return "\(number)"
    }

    private func activityIcon(_ action: String) -> String {
        switch action.lowercased() {
        case "ingest": return "arrow.down.doc"
        case "query": return "bubble.left"
        case "lint": return "stethoscope"
        case "create": return "plus.circle"
        case "update": return "pencil.circle"
        default: return "circle"
        }
    }

    private func pageTypeColor(_ type: PageType) -> Color {
        switch type {
        case .source: return .blue
        case .entity: return .green
        case .concept: return .purple
        case .analysis: return .orange
        case .synthesis: return .pink
        }
    }
}

// MARK: - Metric Card

struct MetricCard: View {
    let title: String
    let value: String
    let icon: String
    let color: Color

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Image(systemName: icon)
                .font(.title3)
                .foregroundStyle(color)

            Text(value)
                .font(.title2.bold().monospaced())

            Text(title)
                .font(.caption)
                .foregroundStyle(.secondary)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 10))
        .overlay(
            RoundedRectangle(cornerRadius: 10)
                .stroke(color.opacity(0.15), lineWidth: 1)
        )
    }
}
