import Foundation
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "WikiViewModel")

@Observable
final class WikiViewModel {
    var pages: [WikiPage] = []
    var filteredPages: [WikiPage] = []
    var selectedType: PageType?
    var searchText = ""
    var isLoading = false
    var isRefreshing = false
    var errorMessage: String?
    var selectedPage: WikiPage?

    private var apiClient: APIClient?
    private var cacheService: CacheService?

    var groupedPages: [(type: PageType, pages: [WikiPage])] {
        let source = searchText.isEmpty ? pages : filteredPages
        let grouped = Dictionary(grouping: source) { $0.type }
        return PageType.allCases.compactMap { type in
            guard let pages = grouped[type], !pages.isEmpty else { return nil }
            return (type: type, pages: pages.sorted { $0.title < $1.title })
        }
    }

    var allTags: [String] {
        let tags = pages.flatMap(\.tags)
        return Array(Set(tags)).sorted()
    }

    var pageCount: Int { pages.count }

    var typeStats: [(type: PageType, count: Int)] {
        PageType.allCases.map { type in
            (type: type, count: pages.filter { $0.type == type }.count)
        }.filter { $0.count > 0 }
    }

    func configure(apiClient: APIClient, cacheService: CacheService) {
        self.apiClient = apiClient
        self.cacheService = cacheService
    }

    @MainActor
    func loadPages() async {
        guard !isLoading else { return }
        isLoading = true
        errorMessage = nil

        // Show cached data first
        if pages.isEmpty, let cache = cacheService {
            let cached = cache.getAllCachedPages()
            if !cached.isEmpty {
                pages = cached
                applyFilter()
            }
        }

        do {
            guard let apiClient else { return }
            let response = try await apiClient.getWikiPages(type: selectedType, pageSize: 200)
            pages = response.items
            applyFilter()
            cacheService?.cachePages(response.items)
            logger.info("Loaded \(response.items.count) pages")
        } catch {
            logger.error("Failed to load pages: \(error.localizedDescription)")
            errorMessage = error.localizedDescription
        }

        isLoading = false
    }

    @MainActor
    func refresh() async {
        isRefreshing = true
        await loadPages()
        isRefreshing = false
    }

    @MainActor
    func loadPageDetail(id: String) async -> WikiPage? {
        // Try cache first
        if let cached = cacheService?.getCachedPage(id: id) {
            selectedPage = cached
        }

        do {
            guard let apiClient else { return nil }
            let page = try await apiClient.getWikiPage(id: id)
            selectedPage = page
            cacheService?.cachePage(page)
            return page
        } catch {
            logger.error("Failed to load page \(id): \(error.localizedDescription)")
            errorMessage = error.localizedDescription
            return selectedPage
        }
    }

    func filterByType(_ type: PageType?) {
        selectedType = type
        Task { @MainActor in
            await loadPages()
        }
    }

    func applyFilter() {
        if searchText.isEmpty {
            filteredPages = pages
        } else {
            let query = searchText.lowercased()
            filteredPages = pages.filter { page in
                page.title.lowercased().contains(query) ||
                page.tags.contains { $0.lowercased().contains(query) } ||
                (page.content?.lowercased().contains(query) ?? false)
            }
        }
    }
}
