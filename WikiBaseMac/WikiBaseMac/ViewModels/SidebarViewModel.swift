import Foundation
import SwiftUI

@Observable
@MainActor
final class SidebarViewModel {
    let apiClient: APIClient

    var tenants: [Tenant] = []
    var selectedTenantId: String?
    var pages: [WikiPage] = []
    var documents: [Document] = []
    var searchQuery = ""
    var searchResults: [SearchResult] = []
    var isLoadingTenants = false
    var isLoadingPages = false
    var isLoadingDocuments = false
    var isSearching = false
    var error: String?

    var selectedTenant: Tenant? {
        tenants.first { $0.id == selectedTenantId }
    }

    var filteredPages: [WikiPage] {
        if searchQuery.isEmpty {
            return pages
        }
        return pages.filter { page in
            page.title.localizedCaseInsensitiveContains(searchQuery) ||
            page.tags.contains { $0.localizedCaseInsensitiveContains(searchQuery) }
        }
    }

    var pagesByType: [PageType: [WikiPage]] {
        Dictionary(grouping: filteredPages, by: \.type)
    }

    init(apiClient: APIClient) {
        self.apiClient = apiClient
    }

    func loadTenants() async {
        isLoadingTenants = true
        error = nil
        do {
            tenants = try await apiClient.listTenants()
            if selectedTenantId == nil, let first = tenants.first {
                selectedTenantId = first.id
                await loadTenantData()
            }
        } catch {
            self.error = error.localizedDescription
        }
        isLoadingTenants = false
    }

    func selectTenant(_ id: String) async {
        selectedTenantId = id
        pages = []
        documents = []
        searchResults = []
        await loadTenantData()
    }

    func loadTenantData() async {
        guard let tenantId = selectedTenantId else { return }
        await withTaskGroup(of: Void.self) { group in
            group.addTask { await self.loadPages(tenantId: tenantId) }
            group.addTask { await self.loadDocuments(tenantId: tenantId) }
        }
    }

    func loadPages(tenantId: String? = nil) async {
        guard let id = tenantId ?? selectedTenantId else { return }
        isLoadingPages = true
        do {
            let response = try await apiClient.listPages(tenantId: id)
            pages = response.items
        } catch {
            self.error = error.localizedDescription
        }
        isLoadingPages = false
    }

    func loadDocuments(tenantId: String? = nil) async {
        guard let id = tenantId ?? selectedTenantId else { return }
        isLoadingDocuments = true
        do {
            let response = try await apiClient.listDocuments(tenantId: id)
            documents = response.items
        } catch {
            self.error = error.localizedDescription
        }
        isLoadingDocuments = false
    }

    func search() async {
        guard let tenantId = selectedTenantId, !searchQuery.isEmpty else {
            searchResults = []
            return
        }
        isSearching = true
        do {
            searchResults = try await apiClient.searchPages(tenantId: tenantId, query: searchQuery)
        } catch {
            self.error = error.localizedDescription
        }
        isSearching = false
    }

    func refresh() async {
        await loadTenantData()
    }
}
