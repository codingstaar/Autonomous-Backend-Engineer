#!/usr/bin/env python3
import os
import sys
import subprocess
import time

# --- Config ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.join(SCRIPT_DIR, "../generated/patient-management-system")

# --- Templates (Simulating LLM Output) ---

POM_XML = """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
	<modelVersion>4.0.0</modelVersion>
	<parent>
		<groupId>org.springframework.boot</groupId>
		<artifactId>spring-boot-starter-parent</artifactId>
		<version>3.2.2</version>
		<relativePath/> 
	</parent>
	<groupId>com.healthcare</groupId>
	<artifactId>patient-management</artifactId>
	<version>0.0.1-SNAPSHOT</version>
	<name>patient-management</name>
	<properties>
		<java.version>21</java.version>
	</properties>
	<dependencies>
		<dependency>
			<groupId>org.springframework.boot</groupId>
			<artifactId>spring-boot-starter-web</artifactId>
		</dependency>
		<dependency>
			<groupId>org.springframework.boot</groupId>
			<artifactId>spring-boot-starter-test</artifactId>
			<scope>test</scope>
		</dependency>
	</dependencies>
</project>
"""

MAIN_APP = """package com.healthcare.patientmanagement;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class PatientManagementApplication {
	public static void main(String[] args) {
		SpringApplication.run(PatientManagementApplication.class, args);
	}
}
"""

CONTROLLER_BUGGY = """package com.healthcare.patientmanagement.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class PatientController {
    
    @GetMapping("/api/health")
    public String healthCheck() {
        return "OK"  // MISSING SEMICOLON - DELIBERATE BUG
    }
}
"""

CONTROLLER_FIXED = """package com.healthcare.patientmanagement.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class PatientController {
    
    @GetMapping("/api/health")
    public String healthCheck() {
        return "OK";
    }
}
"""

TEST_CLASS = """package com.healthcare.patientmanagement;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class PatientManagementApplicationTests {

	@Test
	void contextLoads() {
	}
}
"""

# --- Tools ---

def create_file(path, content):
    full_path = os.path.join(PROJECT_ROOT, path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as f:
        f.write(content)
    print(f"[Tool] Created: {path}")

def run_maven_test():
    print("[Tool] Running: mvn clean test")
    try:
        # Check if mvnw exists, otherwise use mvn
        cmd = "mvn clean test"
        if os.path.exists(os.path.join(PROJECT_ROOT, "mvnw")):
             cmd = "./mvnw clean test"
        
        result = subprocess.run(
            cmd,
            cwd=PROJECT_ROOT,
            shell=True,
            capture_output=True,
            text=True
        )
        return result.returncode, result.stdout + "\n" + result.stderr
    except Exception as e:
        return 1, str(e)

# --- Agent Logic ---

def generate_project(inject_bug=False):
    print("\n[Agent] Generating Spring Boot Project...")
    create_file("pom.xml", POM_XML)
    create_file("src/main/java/com/healthcare/patientmanagement/PatientManagementApplication.java", MAIN_APP)
    create_file("src/test/java/com/healthcare/patientmanagement/PatientManagementApplicationTests.java", TEST_CLASS)
    
    if inject_bug:
        print("[Agent] WARN: Injecting buggy Controller...")
        create_file("src/main/java/com/healthcare/patientmanagement/controller/PatientController.java", CONTROLLER_BUGGY)
    else:
        create_file("src/main/java/com/healthcare/patientmanagement/controller/PatientController.java", CONTROLLER_FIXED)

def attempt_fix(error_log):
    print("\n[Agent] Analyzing error log...")
    if "expected" in error_log or ";" in error_log:
        print("[Agent] DETECTED: Syntax error (missing semicolon).")
        print("[Agent] APPLYING FIX: Re-writing PatientController.java with correct syntax.")
        create_file("src/main/java/com/healthcare/patientmanagement/controller/PatientController.java", CONTROLLER_FIXED)
        return True
    return False

def main():
    print("--- Autonomous Backend Engineer Agent V2 ---")
    
    # 1. Check if project exists, if not generate (with bug)
    if not os.path.exists(PROJECT_ROOT):
        print("[Agent] Project not found. Starting generation phase.")
        generate_project(inject_bug=True)
    else:
        print("[Agent] Project exists. Proceeding to testing.")

    # 2. Test Loop
    max_retries = 3
    for attempt in range(1, max_retries + 1):
        print(f"\n--- Attempt {attempt}/{max_retries} ---")
        
        exit_code, output = run_maven_test()
        
        if exit_code == 0:
            print("\n[Agent] SUCCESS: All tests passed!")
            sys.exit(0)
        else:
            print(f"[Agent] FAILURE: Tests failed with exit code {exit_code}.")
            # print(output[-500:]) # Print last 500 chars of error
            
            if attempt < max_retries:
                if attempt_fix(output):
                    print("[Agent] Fix applied. Retrying...")
                    time.sleep(1) # Wait a bit
                else:
                    print("[Agent] CRITICAL: Could not determine fix.")
                    sys.exit(1)
            else:
                 print("[Agent] FAILED: Max retries reached.")
                 sys.exit(1)

if __name__ == "__main__":
    main()
