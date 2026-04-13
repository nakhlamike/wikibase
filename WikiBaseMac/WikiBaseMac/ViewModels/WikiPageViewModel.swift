import Foundation
import SwiftUI

@Observable
@MainActor
final class WikiPageViewModel {
    let apiClient: APIClient
    let tenantId: String

    var currentPage: WikiPage?
    var versions: [PageVersion] = []
    var relatedPages: [WikiPage] = []
    var isLoading = false
    var isLoadingVersions = false
    var error: String?
    var selectedVersion: PageVersion?
    var showingVersionHistory = false

    init(apiClient: APIClient, tenantId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId
    }

    func loadPage(id: String) async {
        isLoading = true
        error = nil
        do {
            currentPage = try await apiClient.getPage(tenantId: tenantId, pageId: id)
            await loadRelatedPages()
        } catch {
            self.error = error.localizedDescription
        }
        isLoading = false
    }

    func loadVersions() async {
        guard let page = currentPage else { return }
        isLoadingVersions = true
        do {
            versions = try await apiClient.getPageVersions(tenantId: tenantId, pageId: page.id)
        } catch {
            self.error = error.localizedDescription
        }
        isLoadingVersions = false
    }

    private func loadRelatedPages() async {
        guard let page = currentPage, let backlinks = page.backlinks else { return }
        var related: [WikiPage] = []
        for backlinkId in backlinks.prefix(10) {
            do {
                let linkedPage = try await apiClient.getPage(tenantId: tenantId, pageId: backlinkId)
                related.append(linkedPage)
            } catch {
                continue
            }
        }
        relatedPages = related
    }

    func navigateToWikilink(_ title: String) async {
        // Search for a page matching the wikilink title
        do {
            let results = try await apiClient.searchPages(tenantId: tenantId, query: title)
            if let match = results.first {
                await loadPage(id: match.pageId)
            }
        } catch {
            self.error = "Could not find page: \(title)"
        }
    }
}
