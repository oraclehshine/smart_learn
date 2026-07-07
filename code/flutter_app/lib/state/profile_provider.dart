import 'dart:io';
import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:path_provider/path_provider.dart';
import '../models/teacher_profile.dart';
import '../models/model_config.dart';
import '../services/profile_service.dart';

final profileServiceProvider = FutureProvider<ProfileService>((ref) async {
  if (kIsWeb) {
    return ProfileService('memory');
  }
  final dir = await getApplicationDocumentsDirectory();
  final basePath = '${dir.path}/smart_learn';
  await Directory(basePath).create(recursive: true);
  return ProfileService(basePath);
});

class ProfileState {
  final TeacherProfile profile;
  final List<ModelConfig> modelConfigs;
  final bool isLoading;

  const ProfileState({
    this.profile = const TeacherProfile(),
    this.modelConfigs = const [],
    this.isLoading = false,
  });

  ProfileState copyWith({
    TeacherProfile? profile,
    List<ModelConfig>? modelConfigs,
    bool? isLoading,
  }) =>
      ProfileState(
        profile: profile ?? this.profile,
        modelConfigs: modelConfigs ?? this.modelConfigs,
        isLoading: isLoading ?? this.isLoading,
      );
}

class ProfileNotifier extends StateNotifier<ProfileState> {
  final ProfileService _service;

  ProfileNotifier(this._service) : super(const ProfileState()) {
    load();
  }

  Future<void> load() async {
    state = state.copyWith(isLoading: true);
    final profile = await _service.getProfile();
    final configs = await _service.getModelConfigs();
    state = ProfileState(profile: profile, modelConfigs: configs);
  }

  Future<void> saveProfile(TeacherProfile profile) async {
    await _service.saveProfile(profile);
    state = state.copyWith(profile: profile);
  }

  Future<void> saveModelConfig(ModelConfig config) async {
    await _service.saveModelConfig(config);
    final configs = await _service.getModelConfigs();
    state = state.copyWith(modelConfigs: configs);
  }

  Future<void> deleteModelConfig(String id) async {
    await _service.deleteModelConfig(id);
    final configs = await _service.getModelConfigs();
    state = state.copyWith(modelConfigs: configs);
  }

  Future<void> setDefaultConfig(String id, String type) async {
    await _service.setDefaultModelConfig(id, type);
    final configs = await _service.getModelConfigs();
    state = state.copyWith(modelConfigs: configs);
  }

  Future<void> saveAvatar(String path) async {
    await _service.saveAvatar(path);
  }

  Future<String?> getAvatarPath() => _service.getAvatarPath();

  Future<Map<String, dynamic>> testConnection(ModelConfig config) =>
      _service.testConnection(config);
}

final profileProvider = StateNotifierProvider<ProfileNotifier, ProfileState>((ref) {
  final asyncService = ref.watch(profileServiceProvider);
  final service = asyncService.valueOrNull ?? ProfileService('memory');
  return ProfileNotifier(service);
});
