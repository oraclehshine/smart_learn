enum FileType { lessonPlan, paper, document, ppt, analysis, resource, other }

enum FileViewMode { list, grid }

class FileInfo {
  final String path;
  final String name;
  final FileType type;
  final int sizeBytes;
  final DateTime modifiedAt;

  const FileInfo({
    required this.path,
    required this.name,
    required this.type,
    required this.sizeBytes,
    required this.modifiedAt,
  });

  String get sizeFormatted {
    if (sizeBytes < 1024) return '${sizeBytes}B';
    if (sizeBytes < 1024 * 1024) return '${(sizeBytes / 1024).toStringAsFixed(1)}KB';
    return '${(sizeBytes / (1024 * 1024)).toStringAsFixed(1)}MB';
  }

  String get typeLabel {
    switch (type) {
      case FileType.lessonPlan:
        return '教案';
      case FileType.paper:
        return '试卷';
      case FileType.document:
        return '文档';
      case FileType.ppt:
        return 'PPT';
      case FileType.analysis:
        return '分析';
      case FileType.resource:
        return '资源';
      case FileType.other:
        return '其他';
    }
  }

  static FileType typeFromPath(String path) {
    if (path.contains('/lesson_plans/')) return FileType.lessonPlan;
    if (path.contains('/papers/')) return FileType.paper;
    if (path.contains('/documents/')) return FileType.document;
    if (path.contains('/ppts/')) return FileType.ppt;
    if (path.contains('/analyses/')) return FileType.analysis;
    if (path.contains('/resources/')) return FileType.resource;
    return FileType.other;
  }
}

class StorageStats {
  final int usedBytes;
  final int totalBytes;

  const StorageStats({required this.usedBytes, required this.totalBytes});

  double get usageRatio => totalBytes > 0 ? usedBytes / totalBytes : 0;
  String get usedFormatted {
    if (usedBytes < 1024 * 1024) return '${(usedBytes / 1024).toStringAsFixed(1)}KB';
    return '${(usedBytes / (1024 * 1024)).toStringAsFixed(1)}MB';
  }
}
