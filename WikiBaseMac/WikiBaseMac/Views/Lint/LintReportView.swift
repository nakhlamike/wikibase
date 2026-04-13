import SwiftUI

struct LintReportView: View {
    let apiClient: APIClient
    let tenantId: String

    @State private var report: LintReport?
    @State private var isLoading = false
    @State private var isRunning = false
    @State private var error: String?
    @State private var selectedCategory: LintCategory?
    @State private var selectedSeverity: LintSeverity?

    private var filteredIssues: [LintIssue] {
        guard let issues = report?.issues else { return [] }
        var filtered = issues
        if let category = selectedCategory {
            filtered = filtered.filter { $0.category == category }
        }
        if let severity = selectedSeverity {
            filtered = filtered.filter { $0.severity == severity }
        }
        return filtered
    }

    private var groupedIssues: [LintCategory: [LintIssue]] {
        Dictionary(grouping: filteredIssues, by: \.category)
    }

    var body: some View {
        VStack(spacing: 0) {
            lintToolbar
            Divider()

            if isLoading {
                ProgressView("Loading lint report...")
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
            } else if let report {
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        summaryCards(report.summary)
                        issuesList
                    }
                    .padding(20)
                }
            } else {
                emptyState
            }
        }
        .task {
            await loadReport()
        }
    }

    // MARK: - Toolbar

    private var lintToolbar: some View {
        HStack(spacing: 12) {
            Text("Wiki Health Check")
                .font(.headline)

            Spacer()

            Picker("Category", selection: $selectedCategory) {
                Text("All Categories").tag(nil as LintCategory?)
                ForEach(LintCategory.allCases, id: \.self) { cat in
                    Label(cat.displayName, systemImage: cat.iconName)
                        .tag(cat as LintCategory?)
                }
            }
            .frame(width: 180)

            Picker("Severity", selection: $selectedSeverity) {
                Text("All Severities").tag(nil as LintSeverity?)
                Text("Errors").tag(LintSeverity.error as LintSeverity?)
                Text("Warnings").tag(LintSeverity.warning as LintSeverity?)
                Text("Info").tag(LintSeverity.info as LintSeverity?)
            }
            .frame(width: 140)

            Button {
                Task { await runLint() }
            } label: {
                if isRunning {
                    ProgressView()
                        .controlSize(.small)
                } else {
                    Label("Run Health Check", systemImage: "stethoscope")
                }
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.small)
            .disabled(isRunning)
        }
        .padding(.horizontal, 20)
        .padding(.vertical, 12)
        .background(.bar)
    }

    // MARK: - Summary Cards

    private func summaryCards(_ summary: LintSummary) -> some View {
        HStack(spacing: 12) {
            SummaryCard(
                title: "Total Issues",
                value: "\(summary.totalIssues)",
                icon: "list.bullet.clipboard",
                color: .primary
            )
            SummaryCard(
                title: "Errors",
                value: "\(summary.errors)",
                icon: "xmark.circle.fill",
                color: .red
            )
            SummaryCard(
                title: "Warnings",
                value: "\(summary.warnings)",
                icon: "exclamationmark.triangle.fill",
                color: .orange
            )
            SummaryCard(
                title: "Auto-fixable",
                value: "\(summary.autoFixable)",
                icon: "wrench.fill",
                color: .blue
            )
        }
    }

    // MARK: - Issues List

    private var issuesList: some View {
        VStack(alignment: .leading, spacing: 16) {
            ForEach(LintCategory.allCases, id: \.self) { category in
                if let issues = groupedIssues[category], !issues.isEmpty {
                    VStack(alignment: .leading, spacing: 8) {
                        HStack(spacing: 8) {
                            Image(systemName: category.iconName)
                                .foregroundStyle(.secondary)
                            Text(category.displayName)
                                .font(.title3.weight(.semibold))
                            Text("\(issues.count)")
                                .font(.subheadline)
                                .foregroundStyle(.secondary)
                                .padding(.horizontal, 8)
                                .padding(.vertical, 2)
                                .background(.quaternary, in: Capsule())
                        }

                        ForEach(issues) { issue in
                            issueRow(issue)
                        }
                    }
                }
            }
        }
    }

    private func issueRow(_ issue: LintIssue) -> some View {
        HStack(alignment: .top, spacing: 12) {
            Image(systemName: issue.severity.iconName)
                .foregroundStyle(severityColor(issue.severity))
                .font(.title3)

            VStack(alignment: .leading, spacing: 4) {
                Text(issue.message)
                    .font(.subheadline)

                HStack(spacing: 8) {
                    if let pageTitle = issue.pageTitle {
                        Button {
                            if let pageId = issue.pageId {
                                NotificationCenter.default.post(name: .navigateToPage, object: pageId)
                            }
                        } label: {
                            Label(pageTitle, systemImage: "doc.text")
                                .font(.caption)
                        }
                        .buttonStyle(.plain)
                        .foregroundStyle(.tint)
                    }

                    if let suggestion = issue.suggestion {
                        Text(suggestion)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                }

                if issue.autoFixable {
                    Button("Auto-fix") {
                        Task { await fixIssue(issue) }
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.mini)
                    .tint(.blue)
                }
            }

            Spacer()
        }
        .padding(12)
        .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 8))
    }

    // MARK: - Empty State

    private var emptyState: some View {
        VStack(spacing: 20) {
            Spacer()
            Image(systemName: "stethoscope")
                .font(.system(size: 48))
                .foregroundStyle(.secondary)

            Text("No Health Report")
                .font(.title2.bold())

            Text("Run a health check to identify issues\nin your knowledge base.")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .multilineTextAlignment(.center)

            Button {
                Task { await runLint() }
            } label: {
                Label("Run Health Check", systemImage: "stethoscope")
            }
            .buttonStyle(.borderedProminent)
            .controlSize(.large)
            Spacer()
        }
        .frame(maxWidth: .infinity)
    }

    // MARK: - Actions

    private func loadReport() async {
        isLoading = true
        do {
            report = try await apiClient.getLintReport(tenantId: tenantId)
        } catch {
            // Report might not exist yet, that is fine
        }
        isLoading = false
    }

    private func runLint() async {
        isRunning = true
        error = nil
        do {
            _ = try await apiClient.runLint(tenantId: tenantId)
            // Poll for results after a moment
            try await Task.sleep(for: .seconds(2))
            report = try await apiClient.getLintReport(tenantId: tenantId)
        } catch {
            self.error = error.localizedDescription
        }
        isRunning = false
    }

    private func fixIssue(_ issue: LintIssue) async {
        do {
            _ = try await apiClient.fixLintIssues(tenantId: tenantId, issueIds: [issue.id])
            await loadReport()
        } catch {
            self.error = error.localizedDescription
        }
    }

    private func severityColor(_ severity: LintSeverity) -> Color {
        switch severity {
        case .error: return .red
        case .warning: return .orange
        case .info: return .blue
        }
    }
}

// MARK: - Summary Card

struct SummaryCard: View {
    let title: String
    let value: String
    let icon: String
    let color: Color

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Image(systemName: icon)
                    .foregroundStyle(color)
                Spacer()
            }
            Text(value)
                .font(.title.bold().monospaced())
            Text(title)
                .font(.caption)
                .foregroundStyle(.secondary)
        }
        .padding(14)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 10))
    }
}
