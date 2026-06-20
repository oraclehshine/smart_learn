package com.smartlearn.backend.controller;

import com.smartlearn.backend.model.Video;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/videos")
public class VideoController {

    @GetMapping
    public List<Video> list() {
        // 示例返回：实际应从数据库查询
        return List.of(
                new Video(1L, "示例视频：Java 入门", "math", "简介 Java 基础", 3600),
                new Video(2L, "示例视频：数据结构", "cs", "简介常用数据结构", 4200)
        );
    }
}
