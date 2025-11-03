package com.example.spring.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@RestController
public class DemoController {

    // RestTemplate 주입 받기
    private final RestTemplate restTemplate;

    public DemoController(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }
    

    @GetMapping("/call-ai")
    public String callAiServer() {
        List<String> textsToAnalyze= List.of("삼성전자 실적 좋네",
                "오늘 주가 개망했다.",
                "이도 저도 아니네 . 뭐 없다.",
                "가즈아 ! 10만 전자 가자 !!!");

        Map<String, List<String>> requestData = new HashMap<>();
        requestData.put("texts", textsToAnalyze);


        String aiResponse = restTemplate.postForObject(
                "http://127.0.0.1:8000/analyze", // python 서버 주소
                requestData,                     // 보낼 데이터
                String.class                     // ai서버가 반환할 응답의 타입 (일단 String)
        );


        return "AI 서버의 응답: " + aiResponse;
    }
}