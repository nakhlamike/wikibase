import SwiftUI

enum NavigationTab: String, CaseIterable, Identifiable {
    case chat = "Chat"
    case wiki = "Wiki"
    case graph = "Graph"
    case documents = "Documents"
    case lint = "Health"
    case stats = "Stats"

    var id: String { rawValue }

    var iconName: String {
        switch self {
        case .chat: return "bubble.left.and.bubble.right"
        case .wiki: return "book.pages"
        case .graph: return "circle.grid.cross"
        case .documents: return "doc.on.doc"
        case .lint: return "stethoscope"
        case .stats: return "chart.bar"
        }
    }
}

struct ContentView: View {
    let apiClient: APIClient
    let authService: AuthService

    @State private var sidebarVM: SidebarViewModel
    @State private var selectedTab: NavigationTab = .chat
    @State private var selectedPageId: String?
    @State private var columnVisibility: NavigationSplitViewVisibility = .all

    init(apiClient: APIClient, authService: AuthService) {
        self.apiClient = apiClient
        self.authService = authService
        self._sidebarVM = State(initialValue: SidebarViewModel(apiClient: apiClient))
    }

    var body: some View {
        NavigationSplitView(columnVisibility: $columnVisibility) {
            SidebarView(
                viewModel: sidebarVM,
                selectedTab: $selectedTab,
                selectedPageId: $selectedPageId
            )
            .navigationSplitViewColumnWidth(min: 220, ideal: 260, max: 360)
        } detail: {
            detailView
                .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .navigationTitle("")
        .toolbar {
            ToolbarItemGroup(placement: .navigation) {
                toolbarTabs
            }
            ToolbarItemGroup(placement: .primaryAction) {
                toolbarActions
            }
        }
        .task {
            await sidebarVM.loadTenants()
        }
        .onReceive(NotificationCenter.default.publisher(for: .navigateToPage)) { notification in
            if let pageId = notification.object as? String {
                selectedPageId = pageId
                selectedTab = .wiki
            }
        }
    }

    @ViewBuilder
    private var detailView: some View {
        if let tenantId = sidebarVM.selectedTenantId {
            switch selectedTab {
            case .chat:
                ChatView(apiClient: apiClient, tenantId: tenantId)
            case .wiki:
                if let pageId = selectedPageId {
                    PageDetailView(apiClient: apiClient, tenantId: tenantId, pageId: pageId)
                } else {
                    PageListView(
                        apiClient: apiClient,
                        tenantId: tenantId,
                        pages: sidebarVM.pages,
                        onSelectPage: { selectedPageId = $0.id }
                    )
                }
            case .graph:
                GraphView(apiClient: apiClient, tenantId: tenantId)
            case .documents:
                DocumentListView(apiClient: apiClient, tenantId: tenantId)
            case .lint:
                LintReportView(apiClient: apiClient, tenantId: tenantId)
            case .stats:
                DashboardView(apiClient: apiClient, tenantId: tenantId)
            }
        } else {
            ContentUnavailableView(
                "No Tenant Selected",
                systemImage: "building.2",
                description: Text("Select or create a tenant to get started.")
            )
        }
    }

    private var toolbarTabs: some View {
        HStack(spacing: 2) {
            ForEach(NavigationTab.allCases) { tab in
                Button {
                    withAnimation(.easeInOut(duration: 0.2)) {
                        selectedTab = tab
                        if tab != .wiki {
                            selectedPageId = nil
                        }
                    }
                } label: {
                    Label(tab.rawValue, systemImage: tab.iconName)
                        .labelStyle(.titleAndIcon)
                        .font(.subheadline)
                        .padding(.horizontal, 8)
                        .padding(.vertical, 4)
                        .background(
                            selectedTab == tab
                                ? Color.accentColor.opacity(0.15)
                                : Color.clear,
                            in: RoundedRectangle(cornerRadius: 6)
                        )
                }
                .buttonStyle(.plain)
                .foregroundStyle(selectedTab == tab ? .primary : .secondary)
            }
        }
    }

    private var toolbarActions: some View {
        HStack(spacing: 8) {
            if selectedTab == .wiki && selectedPageId != nil {
                Button {
                    selectedPageId = nil
                } label: {
                    Label("Back to List", systemImage: "list.bullet")
                }
            }

            Button {
                Task { await sidebarVM.refresh() }
            } label: {
                Label("Refresh", systemImage: "arrow.clockwise")
            }
            .keyboardShortcut("r", modifiers: .command)
        }
    }
}
