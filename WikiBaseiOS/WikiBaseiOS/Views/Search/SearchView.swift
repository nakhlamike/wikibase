import SwiftUI

struct SearchView: View {
    @Bindable var viewModel: SearchViewModel
    @FocusState private var isSearchFocused: Bool

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                // Filter chips
                if !viewModel.searchText.isEmpty {
                    filterBar
                }

                // Content
                Group {
                    if viewModel.searchText.isEmpty {
                        recentSearchesView
                    } else if viewModel.isSearching {
                        searchingView
                    } else if viewModel.results.isEmpty {
                        noResultsView
                    } else {
                        resultsList
                    }
                }
            }
            .navigationTitle("Search")
            .navigationBarTitleDisplayMode(.large)
            .searchable(
                text: $viewModel.searchText,
                prompt: "Search wiki pages..."
            )
            .onChange(of: viewModel.searchText) { _, _ in
                Task { await viewModel.debouncedSearch() }
            }
            .navigationDestination(for: WikiPage.self) { page in
                SearchPageDetailView(page: page)
            }
        }
    }

    // MARK: - Filter Bar

    private var filterBar: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) {
                ForEach(PageType.allCases) { type in
                    FilterChip(
                        title: type.displayName,
                        icon: type.iconName,
                        isSelected: viewModel.selectedTypes.contains(type)
                    ) {
                        viewModel.toggleType(type)
                        Task { await viewModel.search() }
                    }
                }

                if !viewModel.selectedTypes.isEmpty || !viewModel.selectedTags.isEmpty {
                    Button {
                        viewModel.clearFilters()
                        Task { await viewModel.search() }
                    } label: {
                        HStack(spacing: 3) {
                            Image(systemName: "xmark")
                            Text("Clear")
                        }
                        .font(.caption)
                        .foregroundStyle(.red)
                        .padding(.horizontal, 10)
                        .padding(.vertical, 6)
                    }
                }
            }
            .padding(.horizontal)
            .padding(.vertical, 8)
        }
        .background(Color(.secondarySystemBackground))
    }

    // MARK: - Results List

    private var resultsList: some View {
        List {
            Section {
                Text("\(viewModel.results.count) result\(viewModel.results.count == 1 ? "" : "s")")
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .listRowBackground(Color.clear)
            }

            ForEach(viewModel.results) { page in
                NavigationLink(value: page) {
                    SearchResultRow(page: page, query: viewModel.searchText)
                }
            }
        }
        .listStyle(.insetGrouped)
    }

    // MARK: - Recent Searches

    private var recentSearchesView: some View {
        List {
            if !viewModel.recentSearches.isEmpty {
                Section {
                    ForEach(viewModel.recentSearches, id: \.self) { search in
                        Button {
                            viewModel.searchText = search
                            Task { await viewModel.search() }
                        } label: {
                            HStack(spacing: 10) {
                                Image(systemName: "clock")
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                                Text(search)
                                    .font(.subheadline)
                                    .foregroundStyle(.primary)
                                Spacer()
                                Image(systemName: "arrow.up.left")
                                    .font(.caption2)
                                    .foregroundStyle(.tertiary)
                            }
                        }
                        .swipeActions(edge: .trailing) {
                            Button(role: .destructive) {
                                viewModel.removeRecentSearch(search)
                            } label: {
                                Label("Remove", systemImage: "trash")
                            }
                        }
                    }
                } header: {
                    HStack {
                        Text("Recent Searches")
                        Spacer()
                        Button("Clear All") {
                            viewModel.clearRecentSearches()
                        }
                        .font(.caption)
                    }
                }
            }

            Section {
                VStack(spacing: 8) {
                    Image(systemName: "magnifyingglass")
                        .font(.largeTitle)
                        .foregroundStyle(.secondary)
                    Text("Search your knowledge base")
                        .font(.subheadline)
                        .foregroundStyle(.secondary)
                    Text("Find pages by title, content, or tags")
                        .font(.caption)
                        .foregroundStyle(.tertiary)
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical, 24)
                .listRowBackground(Color.clear)
            }
        }
        .listStyle(.insetGrouped)
    }

    // MARK: - States

    private var searchingView: some View {
        VStack(spacing: 16) {
            ProgressView()
            Text("Searching...")
                .font(.subheadline)
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var noResultsView: some View {
        ContentUnavailableView.search(text: viewModel.searchText)
    }
}

// MARK: - Filter Chip

struct FilterChip: View {
    let title: String
    let icon: String
    let isSelected: Bool
    let action: () -> Void

    var body: some View {
        Button(action: {
            action()
            UIImpactFeedbackGenerator(style: .light).impactOccurred()
        }) {
            HStack(spacing: 4) {
                Image(systemName: icon)
                    .font(.caption2)
                Text(title)
                    .font(.caption.weight(.medium))
            }
            .padding(.horizontal, 10)
            .padding(.vertical, 6)
            .background(isSelected ? Color.accentColor.opacity(0.15) : Color(.tertiarySystemFill))
            .foregroundStyle(isSelected ? Color.accentColor : Color.secondary)
            .clipShape(Capsule())
        }
        .buttonStyle(.plain)
    }
}

// MARK: - Search Result Row

struct SearchResultRow: View {
    let page: WikiPage
    let query: String

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack(spacing: 6) {
                Image(systemName: page.type.iconName)
                    .font(.caption2)
                    .foregroundStyle(typeColor)
                    .frame(width: 20, height: 20)
                    .background(typeColor.opacity(0.12))
                    .clipShape(RoundedRectangle(cornerRadius: 5))

                Text(page.title)
                    .font(.subheadline.weight(.semibold))
                    .lineLimit(1)
            }

            if !page.snippet.isEmpty {
                Text(page.snippet)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                    .lineLimit(3)
            }

            HStack(spacing: 8) {
                Text(page.type.displayName)
                    .font(.caption2.weight(.medium))
                    .foregroundStyle(typeColor)

                if !page.tags.isEmpty {
                    Text(page.tags.prefix(3).joined(separator: ", "))
                        .font(.caption2)
                        .foregroundStyle(.tertiary)
                }

                Spacer()

                Text(page.formattedDate)
                    .font(.caption2)
                    .foregroundStyle(.tertiary)
            }
        }
        .padding(.vertical, 2)
    }

    private var typeColor: Color {
        switch page.type {
        case .source: .blue
        case .entity: .purple
        case .concept: .orange
        case .analysis: .green
        case .synthesis: .pink
        }
    }
}

// MARK: - Search Detail

struct SearchPageDetailView: View {
    let page: WikiPage

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                // Header
                HStack(spacing: 8) {
                    Image(systemName: page.type.iconName)
                        .foregroundStyle(typeColor)
                        .frame(width: 28, height: 28)
                        .background(typeColor.opacity(0.12))
                        .clipShape(RoundedRectangle(cornerRadius: 7))

                    Text(page.type.displayName)
                        .font(.subheadline.weight(.medium))
                        .foregroundStyle(typeColor)
                }

                Text(page.title)
                    .font(.title2.bold())

                Divider()

                if let content = page.content {
                    MarkdownContentView(content: content)
                }

                if !page.tags.isEmpty {
                    CompactTagRow(tags: page.tags, maxDisplayed: 20)
                }
            }
            .padding()
        }
        .navigationTitle(page.title)
        .navigationBarTitleDisplayMode(.inline)
    }

    private var typeColor: Color {
        switch page.type {
        case .source: .blue
        case .entity: .purple
        case .concept: .orange
        case .analysis: .green
        case .synthesis: .pink
        }
    }
}
