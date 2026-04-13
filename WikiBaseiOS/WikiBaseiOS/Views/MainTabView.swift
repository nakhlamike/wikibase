import SwiftUI

struct MainTabView: View {
    @Environment(APIClient.self) private var apiClient
    @Environment(CacheService.self) private var cacheService

    @State private var selectedTab = 0
    @State private var chatVM = ChatViewModel()
    @State private var wikiVM = WikiViewModel()
    @State private var documentsVM = DocumentsViewModel()
    @State private var searchVM = SearchViewModel()

    var body: some View {
        TabView(selection: $selectedTab) {
            ChatView(viewModel: chatVM)
                .tabItem {
                    Label("Chat", systemImage: "bubble.left.and.text.bubble.right")
                }
                .tag(0)

            WikiListView(viewModel: wikiVM)
                .tabItem {
                    Label("Wiki", systemImage: "book.pages")
                }
                .tag(1)

            DocumentsView(viewModel: documentsVM)
                .tabItem {
                    Label("Documents", systemImage: "doc.on.doc")
                }
                .tag(2)

            SearchView(viewModel: searchVM)
                .tabItem {
                    Label("Search", systemImage: "magnifyingglass")
                }
                .tag(3)

            SettingsView()
                .tabItem {
                    Label("Settings", systemImage: "gearshape")
                }
                .tag(4)
        }
        .onAppear {
            configureViewModels()
        }
    }

    private func configureViewModels() {
        chatVM.configure(with: apiClient)
        wikiVM.configure(apiClient: apiClient, cacheService: cacheService)
        documentsVM.configure(apiClient: apiClient, cacheService: cacheService)
        searchVM.configure(with: apiClient)
    }
}
