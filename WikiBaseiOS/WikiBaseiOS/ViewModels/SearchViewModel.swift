import Foundation
import Combine
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "SearchViewModel")

@Observable
final class SearchViewModel {
    var searchText = ""
    var results: [WikiPage] = []
    var isSearching = false
    var selectedTypes: Set<PageType> = []
    var selectedTags: Set<String> = []
    var recentSearches: [String] = []
    var errorMessage: String?
    var availableTags: [String] = []

    private var apiClient: APIClient?
    private var searchTask: Task<Void, Never>?

    private static let recentSearchesKey = "com.wikibase.ios.recentSearches"
    private static let maxRecentSearches = 10

    init() {
        loadRecentSearches()
    }

    func configure(with apiClient: APIClient) {
        self.apiClient = apiClient
    }

    @MainActor
    func search() async {
        let query = searchText.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !query.isEmpty else {
            results = []
            return
        }

        searchTask?.cancel()

        searchTask = Task { @MainActor in
            isSearching = true
            errorMessage = nil

            do {
                guard let apiClient else { return }

                let types = selectedTypes.isEmpty ? nil : Array(selectedTypes)
                let tags = selectedTags.isEmpty ? nil : Array(selectedTags)

                let found = try await apiClient.searchWikiPages(
                    query: query,
                    types: types,
                    tags: tags
                )

                guard !Task.isCancelled else { return }

                results = found
                addToRecentSearches(query)
                logger.info("Search '\(query)' returned \(found.count) results")
            } catch is CancellationError {
                // Ignored
            } catch {
                guard !Task.isCancelled else { return }
                logger.error("Search failed: \(error.localizedDescription)")
                errorMessage = error.localizedDescription
            }

            isSearching = false
        }
    }

    @MainActor
    func debouncedSearch() async {
        searchTask?.cancel()

        searchTask = Task { @MainActor in
            try? await Task.sleep(for: .milliseconds(300))
            guard !Task.isCancelled else { return }
            await search()
        }
    }

    func toggleType(_ type: PageType) {
        if selectedTypes.contains(type) {
            selectedTypes.remove(type)
        } else {
            selectedTypes.insert(type)
        }
    }

    func toggleTag(_ tag: String) {
        if selectedTags.contains(tag) {
            selectedTags.remove(tag)
        } else {
            selectedTags.insert(tag)
        }
    }

    func clearFilters() {
        selectedTypes.removeAll()
        selectedTags.removeAll()
    }

    func clearSearch() {
        searchText = ""
        results = []
        searchTask?.cancel()
    }

    func removeRecentSearch(_ search: String) {
        recentSearches.removeAll { $0 == search }
        saveRecentSearches()
    }

    func clearRecentSearches() {
        recentSearches.removeAll()
        saveRecentSearches()
    }

    // MARK: - Private

    private func addToRecentSearches(_ query: String) {
        recentSearches.removeAll { $0.lowercased() == query.lowercased() }
        recentSearches.insert(query, at: 0)
        if recentSearches.count > Self.maxRecentSearches {
            recentSearches = Array(recentSearches.prefix(Self.maxRecentSearches))
        }
        saveRecentSearches()
    }

    private func loadRecentSearches() {
        recentSearches = UserDefaults.standard.stringArray(forKey: Self.recentSearchesKey) ?? []
    }

    private func saveRecentSearches() {
        UserDefaults.standard.set(recentSearches, forKey: Self.recentSearchesKey)
    }
}
