import SwiftUI

struct WikiListView: View {
    @Bindable var viewModel: WikiViewModel
    @State private var searchText = ""

    var body: some View {
        NavigationStack {
            Group {
                if viewModel.isLoading && viewModel.pages.isEmpty {
                    loadingView
                } else if viewModel.pages.isEmpty {
                    emptyView
                } else {
                    pageList
                }
            }
            .navigationTitle("Wiki")
            .navigationBarTitleDisplayMode(.large)
            .searchable(text: $searchText, prompt: "Search pages...")
            .onChange(of: searchText) { _, newValue in
                viewModel.searchText = newValue
                viewModel.applyFilter()
            }
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Menu {
                        Section("Filter by Type") {
                            Button {
                                viewModel.filterByType(nil)
                            } label: {
                                Label("All Types", systemImage: "square.grid.2x2")
                            }

                            ForEach(PageType.allCases) { type in
                                Button {
                                    viewModel.filterByType(type)
                                } label: {
                                    Label(type.pluralName, systemImage: type.iconName)
                                }
                            }
                        }
                    } label: {
                        Image(systemName: viewModel.selectedType == nil ? "line.3.horizontal.decrease.circle" : "line.3.horizontal.decrease.circle.fill")
                    }
                }
            }
            .task {
                await viewModel.loadPages()
            }
            .refreshable {
                await viewModel.refresh()
            }
        }
    }

    // MARK: - Subviews

    private var pageList: some View {
        List {
            // Stats header
            if searchText.isEmpty {
                statsSection
            }

            // Grouped pages
            ForEach(viewModel.groupedPages, id: \.type) { group in
                Section {
                    ForEach(group.pages) { page in
                        NavigationLink(value: page) {
                            PageListRow(page: page)
                        }
                    }
                } header: {
                    HStack(spacing: 6) {
                        Image(systemName: group.type.iconName)
                        Text(group.type.pluralName)
                        Spacer()
                        Text("\(group.pages.count)")
                            .font(.caption.monospacedDigit())
                            .foregroundStyle(.tertiary)
                    }
                }
            }
        }
        .listStyle(.insetGrouped)
        .navigationDestination(for: WikiPage.self) { page in
            PageView(page: page, viewModel: viewModel)
        }
    }

    private var statsSection: some View {
        Section {
            ScrollView(.horizontal, showsIndicators: false) {
                HStack(spacing: 12) {
                    StatCard(
                        title: "Total Pages",
                        value: "\(viewModel.pageCount)",
                        icon: "book.pages",
                        color: .blue
                    )

                    ForEach(viewModel.typeStats, id: \.type) { stat in
                        StatCard(
                            title: stat.type.pluralName,
                            value: "\(stat.count)",
                            icon: stat.type.iconName,
                            color: typeColor(stat.type)
                        )
                    }
                }
                .padding(.horizontal, 4)
                .padding(.vertical, 2)
            }
        }
        .listRowInsets(EdgeInsets(top: 8, leading: 12, bottom: 8, trailing: 12))
    }

    private var loadingView: some View {
        VStack(spacing: 16) {
            ProgressView()
            Text("Loading wiki pages...")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var emptyView: some View {
        ContentUnavailableView {
            Label("No Wiki Pages", systemImage: "book.pages")
        } description: {
            Text("Upload documents to generate wiki pages, or pull to refresh.")
        }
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

// MARK: - Page List Row

struct PageListRow: View {
    let page: WikiPage

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack(spacing: 6) {
                Text(page.title)
                    .font(.subheadline.weight(.semibold))
                    .lineLimit(2)

                Spacer()

                Text(page.formattedDate)
                    .font(.caption2)
                    .foregroundStyle(.tertiary)
            }

            if !page.snippet.isEmpty {
                Text(page.snippet)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(2)
            }

            if !page.tags.isEmpty {
                CompactTagRow(tags: Array(page.tags.prefix(4)), maxDisplayed: 4)
            }
        }
        .padding(.vertical, 2)
    }
}

// MARK: - Stat Card

struct StatCard: View {
    let title: String
    let value: String
    let icon: String
    let color: Color

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 4) {
                Image(systemName: icon)
                    .font(.caption2)
                Text(title)
                    .font(.caption2)
            }
            .foregroundStyle(color)

            Text(value)
                .font(.title3.bold().monospacedDigit())
                .foregroundStyle(.primary)
        }
        .padding(.horizontal, 12)
        .padding(.vertical, 8)
        .background(color.opacity(0.08))
        .clipShape(RoundedRectangle(cornerRadius: 10))
    }
}
