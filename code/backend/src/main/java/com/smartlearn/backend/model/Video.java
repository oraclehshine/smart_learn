package com.smartlearn.backend.model;

public class Video {
    private Long id;
    private String title;
    private String subject;
    private String description;
    private Integer durationSeconds;

    public Video() {}

    public Video(Long id, String title, String subject, String description, Integer durationSeconds) {
        this.id = id;
        this.title = title;
        this.subject = subject;
        this.description = description;
        this.durationSeconds = durationSeconds;
    }

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public String getTitle() { return title; }
    public void setTitle(String title) { this.title = title; }
    public String getSubject() { return subject; }
    public void setSubject(String subject) { this.subject = subject; }
    public String getDescription() { return description; }
    public void setDescription(String description) { this.description = description; }
    public Integer getDurationSeconds() { return durationSeconds; }
    public void setDurationSeconds(Integer durationSeconds) { this.durationSeconds = durationSeconds; }
}
