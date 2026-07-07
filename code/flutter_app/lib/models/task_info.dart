enum TaskType {
  lessonPlan,
  pptGeneration,
  errorAnalysis,
  knowledgeAssistant,
  paperGeneration;

  String get label {
    switch (this) {
      case TaskType.lessonPlan:
        return '教案生成';
      case TaskType.pptGeneration:
        return 'PPT 生成';
      case TaskType.errorAnalysis:
        return '错题分析';
      case TaskType.knowledgeAssistant:
        return '知识助手';
      case TaskType.paperGeneration:
        return '试卷组卷';
    }
  }

  String get description {
    switch (this) {
      case TaskType.lessonPlan:
        return '根据知识点自动生成标准化教案';
      case TaskType.pptGeneration:
        return '生成知识点讲解幻灯片';
      case TaskType.errorAnalysis:
        return '智能诊断试卷错题并生成分析报告';
      case TaskType.knowledgeAssistant:
        return '搜索网络与本地知识库，生成 7 章结构学习文档';
      case TaskType.paperGeneration:
        return '按题型/难度/题量自动组卷';
    }
  }

  String get icon {
    switch (this) {
      case TaskType.lessonPlan:
        return '📝';
      case TaskType.pptGeneration:
        return '🎨';
      case TaskType.errorAnalysis:
        return '📊';
      case TaskType.knowledgeAssistant:
        return '🧠';
      case TaskType.paperGeneration:
        return '📋';
    }
  }

  String get skillName {
    switch (this) {
      case TaskType.lessonPlan:
        return 'lesson_plan_generation';
      case TaskType.knowledgeAssistant:
        return 'math_knowledge_websearch';
      case TaskType.paperGeneration:
        return 'paper_generation';
      default:
        return '';
    }
  }
}

class TaskInfo {
  final TaskType type;
  final String label;
  final String description;
  final String icon;
  final DateTime? lastUsedAt;

  const TaskInfo({
    required this.type,
    required this.label,
    required this.description,
    required this.icon,
    this.lastUsedAt,
  });

  factory TaskInfo.fromType(TaskType type, {DateTime? lastUsedAt}) {
    return TaskInfo(
      type: type,
      label: type.label,
      description: type.description,
      icon: type.icon,
      lastUsedAt: lastUsedAt,
    );
  }
}

class TaskResult {
  final TaskType taskType;
  final String status;
  final String? markdownContent;
  final String? filePath;
  final Map<String, dynamic>? metadata;

  const TaskResult({
    required this.taskType,
    required this.status,
    this.markdownContent,
    this.filePath,
    this.metadata,
  });
}
