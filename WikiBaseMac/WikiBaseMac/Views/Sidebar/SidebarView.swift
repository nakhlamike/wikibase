import SwiftUI

struct SidebarView: View {
    @Bindable var viewModel: SidebarViewModel
    @Binding var selectedTab: NavigationTab
    @Binding var selectedPageId: String?

    @State private var expandedSections: Set<PageType> = Set(PageType.allCases)

    var body: some View {
        List(selection: $selectedPageId) {
            tenantSection
            searchSection
            pagesSection
            documentsSection
        }
        .listStyle(.sidebar)
        .safeAreaInset(edge: .bottom) {
            sidebarFooter
        }
    }

    // MARK: - Tenant Section

    private var tenantSection: some View {
        Section {
            TenantPicker(
                tenants: viewModel.tenants,
                selectedId: Binding(
                    get: { viewModel.selectedTenantId },
                    set: { id in
                        if let id {
                            Task { await viewModel.selectTenant(id) }
                        }
                    }
                )
            )
        }
    }

    // MARK: - Search Section

    private var searchSection: some View {
        Section {
            SearchBar(
                text: $viewModel.searchQuery,
                placeholder: "Search pages...",
                onSubmit: {
                    Task { await viewModel.search() }
                }
            )

            if !viewModel.searchResults.isEmpty {
                ForEach(viewModel.searchResults) { result in
                    Button {
                        selectedPageId = result.pageId
                        selectedTab = .wiki
                    } label: {
                        HStack(spacing: 8) {
                            Image(systemName: result.type.iconName)
                                .foregroundStyle(pageTypeColor(result.type))
                                .frame(width: 16)
                            VStack(alignment: .leading, spacing: 2) {
                                Text(result.title)
                                    .font(.subheadline)
                                    .lineLimit(1)
                                Text(result.snippet)
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                                    .lineLimit(2)
                            }
                        }
                    }
                    .buttonStyle(.plain)
                }
            }
        } header: {
            Label("Search", systemImage: "magnifyingglass")
        }
    }

    // MARK: - Pages Section

    private var pagesSection: some View {
        Section {
            if viewModel.isLoadingPages {
                HStack {
                    ProgressView()
                        .controlSize(.small)
                    Text("Loading pages...")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            } else {
                ForEach(PageType.allCases, id: \.self) { type in
                    let pagesOfType = viewModel.pagesByType[type] ?? []
                    if !pagesOfType.isEmpty {
                        DisclosureGroup(isExpanded: Binding(
                            get: { expandedSections.contains(type) },
                            set: { isExpanded in
                                if isExpanded {
                                    expandedSections.insert(type)
                                } else {
                                    expandedSections.remove(type)
                                }
                            }
                        )) {
                            ForEach(pagesOfType) { page in
                                sidebarPageRow(page)
                                    .tag(page.id)
                            }
                        } label: {
                            Label {
                                HStack {
                                    Text(type.displayName)
                                    Spacer()
                                    Text("\(pagesOfType.count)")
                                        .font(.caption2)
                                        .padding(.horizontal, 6)
                                        .padding(.vertical, 2)
                                        .background(.quaternary, in: Capsule())
                                }
                            } icon: {
                                Image(systemName: type.iconName)
                                    .foregroundStyle(pageTypeColor(type))
                            }
                        }
                    }
                }
            }
        } header: {
            HStack {
                Label("Pages", systemImage: "book.pages")
                Spacer()
                Text("\(viewModel.pages.count)")
                    .font(.caption2)
                    .foregroundStyle(.secondary)
            }
        }
    }

    private func sidebarPageRow(_ page: WikiPage) -> some View {
        Button {
            selectedPageId = page.id
            selectedTab = .wiki
        } label: {
            HStack(spacing: 6) {
                Text(page.title)
                    .font(.subheadline)
                    .lineLimit(1)
                Spacer()
                if !page.tags.isEmpty {
                    Text("\(page.tags.count)")
                        .font(.caption2)
                        .foregroundStyle(.secondary)
                }
            }
        }
        .buttonStyle(.plain)
    }

    // MARK: - Documents Section

    private var documentsSection: some View {
        Section {
            if viewModel.isLoadingDocuments {
                HStack {
                    ProgressView()
                        .controlSize(.small)
                    Text("Loading documents...")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            } else {
                ForEach(viewModel.documents.prefix(10)) { doc in
                    Button {
                        selectedTab = .documents
                    } label: {
                        HStack(spacing: 8) {
                            StatusBadge(status: doc.status)
                            Text(doc.originalFilename)
                                .font(.subheadline)
                                .lineLimit(1)
                        }
                    }
                    .buttonStyle(.plain)
                }
                if viewModel.documents.count > 10 {
                    Button {
                        selectedTab = .documents
                    } label: {
                        Text("View all \(viewModel.documents.count) documents...")
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    .buttonStyle(.plain)
                }
            }
        } header: {
            HStack {
                Label("Documents", systemImage: "doc.on.doc")
                Spacer()
                Text("\(viewModel.documents.count)")
                    .font(.caption2)
                    .foregroundStyle(.secondary)
            }
        }
    }

    // MARK: - Footer

    private var sidebarFooter: some View {
        VStack(spacing: 8) {
            Divider()
            HStack {
                if let tenant = viewModel.selectedTenant {
                    Image(systemName: "building.2")
                        .foregroundStyle(.secondary)
                    Text(tenant.name)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                Spacer()
                if viewModel.isLoadingPages || viewModel.isLoadingDocuments {
                    ProgressView()
                        .controlSize(.mini)
                }
            }
            .padding(.horizontal, 16)
            .padding(.bottom, 8)
        }
        .background(.bar)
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
