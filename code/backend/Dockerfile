FROM maven:3.9.6-eclipse-temurin-21 as builder
WORKDIR /workspace
COPY pom.xml .
COPY src ./src
RUN mvn -DskipTests package -DskipITs

FROM eclipse-temurin:21-jdk-jammy
WORKDIR /app
COPY --from=builder /workspace/target/*.jar /app/app.jar
EXPOSE 8080
ENTRYPOINT ["java","-jar","/app/app.jar"]
