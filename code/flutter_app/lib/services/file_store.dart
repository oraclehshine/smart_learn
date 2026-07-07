import 'dart:io';
import 'package:path_provider/path_provider.dart';
import '../models/file_info.dart';

class FileStore {
  late Directory _dataDir;

  Future<void> init() async {
    final appDir = await getApplicationDocumentsDirectory();
    _dataDir = Directory('${appDir.path}/smart_learn_data');
    if (!_dataDir.existsSync()) {
      _dataDir.createSync(recursive: true);
      // Create subdirectories
      Directory('${_dataDir.path}/resources').createSync();
      Directory('${_dataDir.path}/generated/lesson_plans').createSync(recursive: true);
      Directory('${_dataDir.path}/generated/papers').createSync(recursive: true);
      Directory('${_dataDir.path}/generated/documents').createSync(recursive: true);
      Directory('${_dataDir.path}/generated/ppts').createSync(recursive: true);
      Directory('${_dataDir.path}/generated/analyses').createSync(recursive: true);
      Directory('${_dataDir.path}/search_saves').createSync(recursive: true);
    }
  }

  /// List files in a directory, optionally filtered by type.
  Future<List<FileInfo>> listDir({
    String subPath = '',
    FileType? filterType,
  }) async {
    final dir = Directory('${_dataDir.path}/$subPath');
    if (!dir.existsSync()) return [];

    final results = <FileInfo>[];
    await for (final entity in dir.list(recursive: true)) {
      if (entity is File) {
        final stat = await entity.stat();
        final fileType = FileInfo.typeFromPath(entity.path);
        if (filterType != null && fileType != filterType) continue;
        results.add(FileInfo(
          path: entity.path,
          name: entity.path.split(Platform.pathSeparator).last,
          type: fileType,
          sizeBytes: stat.size,
          modifiedAt: stat.modified,
        ));
      }
    }
    results.sort((a, b) => b.modifiedAt.compareTo(a.modifiedAt));
    return results;
  }

  /// Read file content as string.
  Future<String> readFile(String path) async {
    final file = File(path);
    if (!file.existsSync()) throw Exception('文件不存在: $path');
    return file.readAsString();
  }

  /// Write content to a file in the data directory.
  Future<String> writeFile({
    required String subPath,
    required String fileName,
    required String content,
  }) async {
    final dir = Directory('${_dataDir.path}/$subPath');
    if (!dir.existsSync()) dir.createSync(recursive: true);
    final file = File('${dir.path}/$fileName');
    await file.writeAsString(content);
    return file.path;
  }

  /// Delete a file.
  Future<void> deleteFile(String path) async {
    final file = File(path);
    if (file.existsSync()) file.deleteSync();
  }

  /// Get storage statistics.
  Future<StorageStats> getStats() async {
    int totalBytes = 0;
    await for (final entity in _dataDir.list(recursive: true)) {
      if (entity is File) {
        totalBytes += await entity.length();
      }
    }
    // Heuristic: assume 500MB available for local data
    const totalAvailable = 500 * 1024 * 1024;
    return StorageStats(usedBytes: totalBytes, totalBytes: totalAvailable);
  }

  /// Get the data directory path.
  String get dataPath => _dataDir.path;
}
