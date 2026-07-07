import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/file_info.dart';
import '../services/file_store.dart';

final fileStoreProvider = Provider<FileStore>((ref) => FileStore());

class ResourceState {
  final List<FileInfo> files;
  final FileType? filterType;
  final FileViewMode viewMode;
  final bool isLoading;
  final StorageStats? stats;
  final String? error;

  const ResourceState({
    this.files = const [],
    this.filterType,
    this.viewMode = FileViewMode.list,
    this.isLoading = false,
    this.stats,
    this.error,
  });

  ResourceState copyWith({
    List<FileInfo>? files,
    FileType? filterType,
    FileViewMode? viewMode,
    bool? isLoading,
    StorageStats? stats,
    String? error,
    bool clearError = false,
    bool clearFilter = false,
  }) {
    return ResourceState(
      files: files ?? this.files,
      filterType: clearFilter ? null : (filterType ?? this.filterType),
      viewMode: viewMode ?? this.viewMode,
      isLoading: isLoading ?? this.isLoading,
      stats: stats ?? this.stats,
      error: clearError ? null : (error ?? this.error),
    );
  }

  List<FileInfo> get filteredFiles {
    if (filterType == null) return files;
    return files.where((f) => f.type == filterType).toList();
  }
}

class ResourceNotifier extends StateNotifier<ResourceState> {
  final FileStore _fileStore;

  ResourceNotifier(this._fileStore) : super(const ResourceState());

  Future<void> init() async {
    await _fileStore.init();
    await loadFiles();
    await loadStats();
  }

  Future<void> loadFiles() async {
    state = state.copyWith(isLoading: true);
    try {
      final files = await _fileStore.listDir();
      state = state.copyWith(files: files, isLoading: false);
    } catch (e) {
      state = state.copyWith(isLoading: false, error: e.toString());
    }
  }

  Future<void> loadStats() async {
    try {
      final stats = await _fileStore.getStats();
      state = state.copyWith(stats: stats);
    } catch (_) {}
  }

  void setFilter(FileType? type) {
    if (type == state.filterType) {
      state = state.copyWith(clearFilter: true);
    } else {
      state = state.copyWith(filterType: type);
    }
  }

  void toggleViewMode() {
    state = state.copyWith(
      viewMode: state.viewMode == FileViewMode.list
          ? FileViewMode.grid
          : FileViewMode.list,
    );
  }

  Future<void> deleteFile(String path) async {
    await _fileStore.deleteFile(path);
    await loadFiles();
    await loadStats();
  }

  String get dataPath => _fileStore.dataPath;
}

final resourceProvider = StateNotifierProvider<ResourceNotifier, ResourceState>((ref) {
  return ResourceNotifier(ref.read(fileStoreProvider));
});
