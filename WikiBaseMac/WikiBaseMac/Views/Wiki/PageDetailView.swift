import SwiftUI

struct PageDetailView: View {
    let apiClient: APIClient
    let tenantId: String
    let pageId: String

    @State private var viewModel: WikiPageViewModel
    @State private var showingVersions = false

    init(apiClient: APIClient, tenantId: String, pageId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId
        self.pageId = pageId
        self._viewModel = State(initialValue: WikiPageViewModel(apiClient: apiClient, tenantId: tenantId))
    }

    var body: some View {
        Group {
            if viewModel.isLoading {
                ProgressView("Loading page...")
                    .frame(maxWidth: .infinity, maxHeight: .infinity)
            } else if let page = viewModel.currentPage {
                pageContent(page)
            } else if let error = viewModel.error {
                ContentUnavailableView(
                    "Error Loading Page",
                    systemImage: "exclamationmark.triangle",
                    description: Text(error)
                )
            } else {
                ContentUnavailableView(
                    "Select a Page",
                    systemImage: "doc.text",
                    description: Text("Choose a page from the sidebar to view its content.")
                )
            }
        }
        .task {
            await viewModel.loadPage(id: pageId)
        }
        .onChange(of: pageId) {
            Task { await viewModel.loadPage(id: pageId) }
        }
    }

    private func pageContent(_ page: WikiPage) -> some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 0) {
                // Page header
                pageHeader(page)

                Divider()
                    .padding(.horizontal, 32)

                // Main content
                VStack(alignment: .leading, spacing: 20) {
                    MarkdownRenderer(
                        content: page.content,
                        onWikilinkTap: { title in
                            Task { await viewModel.navigateToWikilink(title) }
                        }
                    )
                }
                .padding(32)
                .frame(maxWidth: 800, alignment: .leading)

                Divider()
                    .padding(.horizontal, 32)

                // Footer sections
                VStack(alignment: .leading, spacing: 24) {
                    // Tags
                    if !page.tags.isEmpty {
                        tagsSection(page.tags)
                    }

                    // Sources
                    if !page.sources.isEmpty {
                        sourcesSection(page.sources)
                    }

                    // Related pages
                    if !viewModel.relatedPages.isEmpty {
                        relatedSection(viewModel.relatedPages)
                    }

                    // Metadata
                    metadataSection(page)
                }
                .padding(32)
            }
        }
        .sheet(isPresented: $showingVersions) {
            versionHistorySheet
        }
    }

    // MARK: - Header

    private func pageHeader(_ page: WikiPage) -> some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 12) {
                Image(systemName: page.type.iconName)
                    .font(.title2)
                    .foregroundStyle(pageTypeColor(page.type))

                VStack(alignment: .leading, spacing: 4) {
                    Text(page.title)
                        .font(.largeTitle.bold())

                    HStack(spacing: 16) {
                        Label(page.type.singularName, systemImage: page.type.iconName)
                        Label("\(page.wordCount) words", systemImage: "text.word.spacing")
                        Label("\(page.linkCount) links", systemImage: "link")
                        Label("Updated \(page.updatedAt, style: .relative)", systemImage: "clock")
                    }
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                }

                Spacer()

                HStack(spacing: 8) {
                    Button {
                        showingVersions = true
                        Task { await viewModel.loadVersions() }
                    } label: {
                        Label("History", systemImage: "clock.arrow.circlepath")
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)

                    Button {
                        NSPasteboard.general.clearContents()
                        NSPasteboard.general.setString(page.content, forType: .string)
                    } label: {
                        Label("Copy", systemImage: "doc.on.doc")
                    }
                    .buttonStyle(.bordered)
                    .controlSize(.small)
                }
            }
        }
        .padding(32)
    }

    // MARK: - Tags Section

    private func tagsSection(_ tags: [String]) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Tags")
                .font(.headline)

            FlowLayout(spacing: 6) {
                ForEach(tags, id: \.self) { tag in
                    TagPill(text: tag, color: .secondary)
                }
            }
        }
    }

    // MARK: - Sources Section

    private func sourcesSection(_ sources: [String]) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Sources")
                .font(.headline)

            ForEach(sources, id: \.self) { source in
                HStack(spacing: 8) {
                    Image(systemName: "doc.text")
                        .foregroundStyle(.secondary)
                    Text(source)
                        .font(.subheadline)
                }
            }
        }
    }

    // MARK: - Related Pages

    private func relatedSection(_ related: [WikiPage]) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("See Also")
                .font(.headline)

            ForEach(related) { relatedPage in
                Button {
                    NotificationCenter.default.post(
                        name: .navigateToPage,
                        object: relatedPage.id
                    )
                } label: {
                    HStack(spacing: 8) {
                        Image(systemName: relatedPage.type.iconName)
                            .foregroundStyle(pageTypeColor(relatedPage.type))
                        Text(relatedPage.title)
                            .font(.subheadline)
                    }
                }
                .buttonStyle(.plain)
            }
        }
    }

    // MARK: - Metadata

    private func metadataSection(_ page: WikiPage) -> some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Metadata")
                .font(.headline)

            Grid(alignment: .leading, horizontalSpacing: 16, verticalSpacing: 6) {
                GridRow {
                    Text("Created").foregroundStyle(.secondary)
                    Text(page.createdAt, style: .date)
                }
                GridRow {
                    Text("Updated").foregroundStyle(.secondary)
                    Text(page.updatedAt, style: .date)
                }
                GridRow {
                    Text("ID").foregroundStyle(.secondary)
                    Text(page.id)
                        .font(.caption.monospaced())
                }
                if let meta = page.metadata {
                    if let author = meta.author {
                        GridRow {
                            Text("Author").foregroundStyle(.secondary)
                            Text(author)
                        }
                    }
                    if let url = meta.url {
                        GridRow {
                            Text("URL").foregroundStyle(.secondary)
                            Link(url, destination: URL(string: url) ?? URL(string: "about:blank")!)
                                .font(.subheadline)
                        }
                    }
                }
            }
            .font(.subheadline)
        }
    }

    // MARK: - Version History Sheet

    private var versionHistorySheet: some View {
        NavigationStack {
            List {
                if viewModel.isLoadingVersions {
                    ProgressView("Loading versions...")
                } else if viewModel.versions.isEmpty {
                    Text("No version history available.")
                        .foregroundStyle(.secondary)
                } else {
                    ForEach(viewModel.versions) { version in
                        VStack(alignment: .leading, spacing: 4) {
                            HStack {
                                Text("Version \(version.version)")
                                    .font(.headline)
                                Spacer()
                                Text(version.createdAt, style: .date)
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                            }
                            if let desc = version.changeDescription {
                                Text(desc)
                                    .font(.subheadline)
                                    .foregroundStyle(.secondary)
                            }
                        }
                        .padding(.vertical, 4)
                    }
                }
            }
            .navigationTitle("Version History")
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Done") { showingVersions = false }
                }
            }
        }
        .frame(minWidth: 500, minHeight: 400)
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

// MARK: - Flow Layout

struct FlowLayout: Layout {
    var spacing: CGFloat = 8

    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let result = layout(proposal: proposal, subviews: subviews)
        return result.size
    }

    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        let result = layout(proposal: proposal, subviews: subviews)
        for (index, position) in result.positions.enumerated() {
            subviews[index].place(
                at: CGPoint(x: bounds.minX + position.x, y: bounds.minY + position.y),
                proposal: .unspecified
            )
        }
    }

    private func layout(proposal: ProposedViewSize, subviews: Subviews) -> (size: CGSize, positions: [CGPoint]) {
        let maxWidth = proposal.width ?? .infinity
        var positions: [CGPoint] = []
        var x: CGFloat = 0
        var y: CGFloat = 0
        var rowHeight: CGFloat = 0
        var maxX: CGFloat = 0

        for subview in subviews {
            let size = subview.sizeThatFits(.unspecified)
            if x + size.width > maxWidth && x > 0 {
                x = 0
                y += rowHeight + spacing
                rowHeight = 0
            }
            positions.append(CGPoint(x: x, y: y))
            rowHeight = max(rowHeight, size.height)
            x += size.width + spacing
            maxX = max(maxX, x)
        }

        return (CGSize(width: maxX, height: y + rowHeight), positions)
    }
}
