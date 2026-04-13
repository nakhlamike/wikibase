import SwiftUI

struct PageListView: View {
    let apiClient: APIClient
    let tenantId: String
    let pages: [WikiPage]
    let onSelectPage: (WikiPage) -> Void

    @State private var filterType: PageType?
    @State private var searchText = ""
    @State private var sortBy: SortOption = .updated

    enum SortOption: String, CaseIterable {
        case updated = "Recently Updated"
        case created = "Recently Created"
        case title = "Title A-Z"
        case wordCount = "Word Count"
        case linkCount = "Link Count"
    }

    private var filteredPages: [WikiPage] {
        var result = pages

        if let filterType {
            result = result.filter { $0.type == filterType }
        }

        if !searchText.isEmpty {
            result = result.filter {
                $0.title.localizedCaseInsensitiveContains(searchText) ||
                $0.tags.contains { $0.localizedCaseInsensitiveContains(searchText) }
            }
        }

        switch sortBy {
        case .updated: result.sort { $0.updatedAt > $1.updatedAt }
        case .created: result.sort { $0.createdAt > $1.createdAt }
        case .title: result.sort { $0.title.localizedCaseInsensitiveCompare($1.title) == .orderedAscending }
        case .wordCount: result.sort { $0.wordCount > $1.wordCount }
        case .linkCount: result.sort { $0.linkCount > $1.linkCount }
        }

        return result
    }

    private var groupedPages: [PageType: [WikiPage]] {
        Dictionary(grouping: filteredPages, by: \.type)
    }

    var body: some View {
        VStack(spacing: 0) {
            // Toolbar
            HStack(spacing: 12) {
                SearchBar(text: $searchText, placeholder: "Filter pages...")
                    .frame(maxWidth: 300)

                Picker("Type", selection: $filterType) {
                    Text("All Types").tag(nil as PageType?)
                    ForEach(PageType.allCases, id: \.self) { type in
                        Label(type.displayName, systemImage: type.iconName)
                            .tag(type as PageType?)
                    }
                }
                .frame(width: 160)

                Picker("Sort", selection: $sortBy) {
                    ForEach(SortOption.allCases, id: \.self) { option in
                        Text(option.rawValue).tag(option)
                    }
                }
                .frame(width: 180)

                Spacer()

                Text("\(filteredPages.count) pages")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
            .padding(.horizontal, 20)
            .padding(.vertical, 12)
            .background(.bar)

            Divider()

            // Page grid
            ScrollView {
                if filteredPages.isEmpty {
                    ContentUnavailableView(
                        "No Pages Found",
                        systemImage: "book.pages",
                        description: Text(searchText.isEmpty ? "No wiki pages have been created yet." : "No pages match your search.")
                    )
                    .padding(.top, 60)
                } else {
                    LazyVStack(alignment: .leading, spacing: 24, pinnedViews: .sectionHeaders) {
                        ForEach(PageType.allCases, id: \.self) { type in
                            if let typePages = groupedPages[type], !typePages.isEmpty {
                                Section {
                                    LazyVGrid(
                                        columns: [GridItem(.adaptive(minimum: 280, maximum: 400), spacing: 16)],
                                        spacing: 16
                                    ) {
                                        ForEach(typePages) { page in
                                            PageCard(page: page)
                                                .onTapGesture {
                                                    onSelectPage(page)
                                                }
                                        }
                                    }
                                } header: {
                                    sectionHeader(type: type, count: typePages.count)
                                }
                            }
                        }
                    }
                    .padding(20)
                }
            }
        }
    }

    private func sectionHeader(type: PageType, count: Int) -> some View {
        HStack(spacing: 8) {
            Image(systemName: type.iconName)
                .foregroundStyle(typeColor(type))
            Text(type.displayName)
                .font(.title3.weight(.semibold))
            Text("\(count)")
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .padding(.horizontal, 8)
                .padding(.vertical, 2)
                .background(.quaternary, in: Capsule())
            Spacer()
        }
        .padding(.vertical, 8)
        .padding(.horizontal, 4)
        .background(.bar.opacity(0.8))
    }

    private func typeColor(_ type: PageType) -> Color {
        switch type {
        case .source: return .blue
        case .entity: return .green
        case .concept: return .purple
        case .analysis: return .orange
        case .synthesis: return .pink
        }
    }
}

// MARK: - Page Card

struct PageCard: View {
    let page: WikiPage

    private var typeColor: Color {
        switch page.type {
        case .source: return .blue
        case .entity: return .green
        case .concept: return .purple
        case .analysis: return .orange
        case .synthesis: return .pink
        }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            // Header
            HStack(spacing: 8) {
                Image(systemName: page.type.iconName)
                    .foregroundStyle(typeColor)
                    .font(.subheadline)

                Text(page.title)
                    .font(.headline)
                    .lineLimit(2)

                Spacer()
            }

            // Content preview
            Text(page.content.prefix(150))
                .font(.subheadline)
                .foregroundStyle(.secondary)
                .lineLimit(3)

            Spacer(minLength: 0)

            // Tags
            if !page.tags.isEmpty {
                ScrollView(.horizontal, showsIndicators: false) {
                    HStack(spacing: 4) {
                        ForEach(page.tags.prefix(4), id: \.self) { tag in
                            TagPill(text: tag, color: typeColor)
                        }
                        if page.tags.count > 4 {
                            Text("+\(page.tags.count - 4)")
                                .font(.caption2)
                                .foregroundStyle(.secondary)
                        }
                    }
                }
            }

            // Footer metadata
            HStack(spacing: 12) {
                Label("\(page.wordCount)", systemImage: "text.word.spacing")
                Label("\(page.linkCount)", systemImage: "link")
                Spacer()
                Text(page.updatedAt, style: .relative)
            }
            .font(.caption2)
            .foregroundStyle(.tertiary)
        }
        .padding(14)
        .frame(height: 180)
        .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 10))
        .overlay(
            RoundedRectangle(cornerRadius: 10)
                .stroke(typeColor.opacity(0.2), lineWidth: 1)
        )
        .shadow(color: .black.opacity(0.03), radius: 4, y: 2)
        .contentShape(Rectangle())
    }
}
