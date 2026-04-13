import SwiftUI

struct SettingsView: View {
    let authService: AuthService
    var onSave: (() -> Void)?

    @State private var endpoint: String = ""
    @State private var apiKey: String = ""
    @State private var isTestingConnection = false
    @State private var connectionTestResult: ConnectionTestResult?
    @State private var selectedTab: SettingsTab = .connection

    enum SettingsTab: String, CaseIterable {
        case connection = "Connection"
        case appearance = "Appearance"
        case advanced = "Advanced"

        var icon: String {
            switch self {
            case .connection: return "network"
            case .appearance: return "paintbrush"
            case .advanced: return "gearshape.2"
            }
        }
    }

    enum ConnectionTestResult {
        case success
        case failure(String)
    }

    var body: some View {
        TabView(selection: $selectedTab) {
            connectionTab
                .tabItem {
                    Label("Connection", systemImage: "network")
                }
                .tag(SettingsTab.connection)

            appearanceTab
                .tabItem {
                    Label("Appearance", systemImage: "paintbrush")
                }
                .tag(SettingsTab.appearance)

            advancedTab
                .tabItem {
                    Label("Advanced", systemImage: "gearshape.2")
                }
                .tag(SettingsTab.advanced)
        }
        .frame(width: 500, height: 360)
        .onAppear {
            endpoint = authService.endpoint ?? ""
            apiKey = authService.apiKey ?? ""
        }
    }

    // MARK: - Connection Tab

    private var connectionTab: some View {
        Form {
            Section("API Configuration") {
                TextField("API Endpoint", text: $endpoint, prompt: Text("https://api.example.com"))
                    .textFieldStyle(.roundedBorder)

                SecureField("API Key", text: $apiKey, prompt: Text("Enter your API key"))
                    .textFieldStyle(.roundedBorder)
            }

            Section {
                HStack {
                    Button("Test Connection") {
                        Task { await testConnection() }
                    }
                    .disabled(endpoint.isEmpty || apiKey.isEmpty || isTestingConnection)

                    if isTestingConnection {
                        ProgressView()
                            .controlSize(.small)
                    }

                    if let result = connectionTestResult {
                        switch result {
                        case .success:
                            Label("Connected", systemImage: "checkmark.circle.fill")
                                .foregroundStyle(.green)
                        case .failure(let message):
                            Label(message, systemImage: "xmark.circle.fill")
                                .foregroundStyle(.red)
                        }
                    }

                    Spacer()

                    Button("Save") {
                        saveSettings()
                    }
                    .buttonStyle(.borderedProminent)
                    .disabled(endpoint.isEmpty || apiKey.isEmpty)
                }
            }

            Section {
                Button("Clear Credentials", role: .destructive) {
                    authService.clearCredentials()
                    endpoint = ""
                    apiKey = ""
                    connectionTestResult = nil
                }
            }
        }
        .formStyle(.grouped)
        .padding()
    }

    // MARK: - Appearance Tab

    @AppStorage("sidebarWidth") private var sidebarWidth: Double = 260
    @AppStorage("fontSize") private var fontSize: Double = 14
    @AppStorage("showPageIcons") private var showPageIcons: Bool = true
    @AppStorage("compactMode") private var compactMode: Bool = false

    private var appearanceTab: some View {
        Form {
            Section("Layout") {
                Slider(value: $sidebarWidth, in: 200...400, step: 10) {
                    Text("Sidebar Width: \(Int(sidebarWidth))px")
                }

                Toggle("Compact Mode", isOn: $compactMode)
                Toggle("Show Page Type Icons", isOn: $showPageIcons)
            }

            Section("Typography") {
                Slider(value: $fontSize, in: 11...18, step: 1) {
                    Text("Font Size: \(Int(fontSize))pt")
                }
            }
        }
        .formStyle(.grouped)
        .padding()
    }

    // MARK: - Advanced Tab

    @AppStorage("maxSearchResults") private var maxSearchResults: Int = 50
    @AppStorage("queryTimeout") private var queryTimeout: Int = 60
    @AppStorage("enableWebSocket") private var enableWebSocket: Bool = true
    @AppStorage("debugMode") private var debugMode: Bool = false

    private var advancedTab: some View {
        Form {
            Section("Query") {
                Stepper("Max Search Results: \(maxSearchResults)", value: $maxSearchResults, in: 10...200, step: 10)
                Stepper("Query Timeout: \(queryTimeout)s", value: $queryTimeout, in: 10...300, step: 10)
            }

            Section("Network") {
                Toggle("Enable WebSocket for Live Updates", isOn: $enableWebSocket)
            }

            Section("Developer") {
                Toggle("Debug Mode", isOn: $debugMode)

                if debugMode {
                    HStack {
                        Text("Endpoint:")
                            .foregroundStyle(.secondary)
                        Text(endpoint)
                            .font(.caption.monospaced())
                    }

                    Button("Copy API Configuration") {
                        let config = """
                        Endpoint: \(endpoint)
                        API Key: \(String(repeating: "*", count: max(0, apiKey.count - 4)))\(apiKey.suffix(4))
                        """
                        NSPasteboard.general.clearContents()
                        NSPasteboard.general.setString(config, forType: .string)
                    }
                }
            }
        }
        .formStyle(.grouped)
        .padding()
    }

    // MARK: - Actions

    private func testConnection() async {
        isTestingConnection = true
        connectionTestResult = nil

        let normalizedEndpoint = endpoint.hasSuffix("/") ? String(endpoint.dropLast()) : endpoint
        let client = APIClient(baseURL: normalizedEndpoint, apiKey: apiKey)

        do {
            _ = try await client.healthCheck()
            connectionTestResult = .success
        } catch {
            connectionTestResult = .failure(error.localizedDescription)
        }

        isTestingConnection = false
    }

    private func saveSettings() {
        let normalizedEndpoint = endpoint.hasSuffix("/") ? String(endpoint.dropLast()) : endpoint
        authService.save(endpoint: normalizedEndpoint, apiKey: apiKey)
        onSave?()
    }
}
