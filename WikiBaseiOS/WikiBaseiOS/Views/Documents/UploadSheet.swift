import SwiftUI
import UniformTypeIdentifiers

struct UploadSheet: View {
    @Bindable var viewModel: DocumentsViewModel
    @Environment(\.dismiss) private var dismiss

    @State private var selectedFileURL: URL?
    @State private var selectedFileName: String?
    @State private var selectedFileSize: String?
    @State private var showFilePicker = false
    @State private var tags: String = ""

    var body: some View {
        NavigationStack {
            VStack(spacing: 24) {
                // Upload area
                if viewModel.isUploading {
                    uploadingView
                } else if let fileName = selectedFileName {
                    selectedFileView(fileName)
                } else {
                    filePickerArea
                }

                // Tags input
                VStack(alignment: .leading, spacing: 6) {
                    Label("Tags (optional)", systemImage: "tag")
                        .font(.caption.weight(.medium))
                        .foregroundStyle(.secondary)

                    TextField("comma-separated tags", text: $tags)
                        .textFieldStyle(.roundedBorder)
                        .autocapitalization(.none)
                        .disableAutocorrection(true)
                }
                .padding(.horizontal)

                Spacer()

                // Upload button
                Button {
                    UIImpactFeedbackGenerator(style: .medium).impactOccurred()
                    uploadFile()
                } label: {
                    Text("Upload")
                        .fontWeight(.semibold)
                        .frame(maxWidth: .infinity)
                        .frame(height: 44)
                }
                .buttonStyle(.borderedProminent)
                .disabled(selectedFileURL == nil || viewModel.isUploading)
                .padding(.horizontal)
                .padding(.bottom)
            }
            .padding(.top, 24)
            .navigationTitle("Upload Document")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .topBarLeading) {
                    Button("Cancel") {
                        dismiss()
                    }
                }
            }
            .fileImporter(
                isPresented: $showFilePicker,
                allowedContentTypes: DocumentsViewModel.supportedTypes,
                allowsMultipleSelection: false
            ) { result in
                handleFileSelection(result)
            }
        }
        .presentationDetents([.medium])
        .presentationDragIndicator(.visible)
    }

    // MARK: - Subviews

    private var filePickerArea: some View {
        VStack(spacing: 16) {
            Button {
                showFilePicker = true
            } label: {
                VStack(spacing: 12) {
                    Image(systemName: "doc.badge.plus")
                        .font(.system(size: 40))
                        .foregroundStyle(.tint)

                    Text("Choose File")
                        .font(.headline)

                    Text("PDF, Text, Markdown, HTML, JSON")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity)
                .frame(height: 160)
                .background(Color(.tertiarySystemFill))
                .clipShape(RoundedRectangle(cornerRadius: 16))
                .overlay(
                    RoundedRectangle(cornerRadius: 16)
                        .strokeBorder(style: StrokeStyle(lineWidth: 2, dash: [8, 4]))
                        .foregroundStyle(Color(.tertiaryLabel))
                )
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal)
    }

    private func selectedFileView(_ fileName: String) -> some View {
        HStack(spacing: 12) {
            Image(systemName: "doc.fill")
                .font(.title2)
                .foregroundStyle(.tint)
                .frame(width: 44, height: 44)
                .background(Color.accentColor.opacity(0.1))
                .clipShape(RoundedRectangle(cornerRadius: 10))

            VStack(alignment: .leading, spacing: 2) {
                Text(fileName)
                    .font(.subheadline.weight(.medium))
                    .lineLimit(1)

                if let size = selectedFileSize {
                    Text(size)
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }

            Spacer()

            Button {
                selectedFileURL = nil
                selectedFileName = nil
                selectedFileSize = nil
            } label: {
                Image(systemName: "xmark.circle.fill")
                    .foregroundStyle(.secondary)
            }
        }
        .padding()
        .background(Color(.secondarySystemBackground))
        .clipShape(RoundedRectangle(cornerRadius: 12))
        .padding(.horizontal)
    }

    private var uploadingView: some View {
        VStack(spacing: 16) {
            ProgressRing(progress: viewModel.uploadProgress, size: 60)

            Text("Uploading...")
                .font(.subheadline.weight(.medium))

            Text("\(Int(viewModel.uploadProgress * 100))%")
                .font(.caption.monospacedDigit())
                .foregroundStyle(.secondary)
        }
        .frame(maxWidth: .infinity)
        .frame(height: 160)
        .background(Color(.tertiarySystemFill))
        .clipShape(RoundedRectangle(cornerRadius: 16))
        .padding(.horizontal)
    }

    // MARK: - Actions

    private func handleFileSelection(_ result: Result<[URL], Error>) {
        switch result {
        case .success(let urls):
            guard let url = urls.first else { return }
            guard url.startAccessingSecurityScopedResource() else { return }
            defer { url.stopAccessingSecurityScopedResource() }

            selectedFileURL = url
            selectedFileName = url.lastPathComponent

            if let attrs = try? FileManager.default.attributesOfItem(atPath: url.path),
               let size = attrs[.size] as? Int {
                let formatter = ByteCountFormatter()
                formatter.countStyle = .file
                selectedFileSize = formatter.string(fromByteCount: Int64(size))
            }
        case .failure:
            break
        }
    }

    private func uploadFile() {
        guard let url = selectedFileURL else { return }

        guard url.startAccessingSecurityScopedResource() else { return }
        defer { url.stopAccessingSecurityScopedResource() }

        guard let data = try? Data(contentsOf: url) else { return }

        let mimeType = DocumentsViewModel.mimeType(for: url)
        let filename = url.lastPathComponent

        Task {
            await viewModel.uploadDocument(
                data: data,
                filename: filename,
                mimeType: mimeType
            )
            dismiss()
        }
    }
}
