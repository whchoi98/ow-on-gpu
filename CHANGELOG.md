# Changelog

[![English](https://img.shields.io/badge/lang-English-blue.svg)](#english)
[![한국어](https://img.shields.io/badge/lang-한국어-red.svg)](#한국어)

---

<a id="english"></a>

# English

All notable changes to this project will be documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.3.0] - 2026-12-13

### Added

- Accept a short ID without `@` on the sign-in page and send it to Cognito as `<ID>@example.com`, because the user pool takes only email-format usernames

## [1.2.0] - 2026-12-06

### Added

- Add comparison measurements of Gemma with the MTP assistant and with the NVFP4 checkpoint at S1, and of the weight load of both models with a loader concurrency of 64 (`docs/08-results.md`)

### Changed

- Move the Decider to Strands Decider v2 12B (`strands-decider-12B-gemma4-v2-2611`) on one g6e.xlarge node, served from an image built from the upstream Dockerfile at v0.4.0 with `k8s/decider/install.sh` (ADR-002)
- Load three repositories in the model sync Job: the Decider v2 checkpoint holds the full weights, so the v1 checkpoint and its base model are no longer loaded
- Show the Decider v2 name, node and measured values on the page, in the infographics and in the three blog drafts
- Update the estimated fixed cost to about 11.35 USD per hour for the price of the new Decider node
- Run the model sync Job on the dedicated `model-sync` NodePool in the public subnets instead of the system NodePool, so downloads from Hugging Face bypass the NAT gateways and uploads go through the S3 gateway endpoint (ADR-003)
- Fix the Gemma KV cache at 7.15 GiB with `--kv-cache-memory-bytes` instead of `--gpu-memory-utilization 0.90`
- Show the model sync NodePool and the fixed Gemma KV cache on the page and in the infographics

### Removed

- Remove the working folders of the three blog drafts from the repository; the drafts are kept outside it

### Fixed

- Show the masking characters in the password field of the sign-in page: the `@font-face` rules of NanumSquareOTF carry a `unicode-range` of the characters the typeface draws, so `•`, Hanja and the Hangul syllables it leaves blank are drawn with a fallback font

## [1.1.0] - 2026-11-17

### Changed

- Keep the descriptions of all eight steps below the map in the API call view instead of showing only the current step

## [1.0.0] - 2026-11-17

### Added

- Add the EKS cluster, the Karpenter NodePools and the S3 model bucket for serving on g6e.4xlarge nodes
- Add a Job that loads model weights from Hugging Face into S3 so serving pods read only from S3
- Add vLLM v0.33.0 deployments for Gemma 4 31B and Qwen3.8-27B with compile caches restored from S3
- Add the inference gateway with one InferencePool and endpoint picker per model
- Add the Strands Decider 2B service behind the gateway path `/decide`
- Add the sleep schedule and the wake API for Qwen
- Add the BFF with Cognito login, routing rules, an order lookup tool and SSE relay
- Add the check page with request, chat, benchmark, routing, status and architecture views
- Add metrics collection to Amazon Managed Service for Prometheus and a serving dashboard
- Add measurement scripts for cold start, sleep recovery, TTFT by segment, throughput under the SLO and priority
- Add a web search tool that calls Amazon Bedrock AgentCore Web Search and numbers its sources
- Add the API call view, the build steps view and a Korean and English switch to the check page
- Add English texts in the BFF, selected by the `x-lang` request header
- Add the `fallback` value of the `x-bff-search` response header for requests sent with the default handling
- Add `scripts/mask-identifiers.py` and a pre-commit check that keep environment identifiers such as account IDs, ARNs and CloudFront addresses out of committed files

### Changed

- Move the BFF from ECS Fargate to EKS pods on a Graviton NodePool behind an ALB created by the AWS Load Balancer Controller
- Run the Qwen node On-Demand instead of Spot
- Opt the BFF pods out of the automatic instrumentation added by a cluster webhook
- Track placeholder-only `*.example` files instead of the five files that hold environment-specific values
- Write the streaming unit as "Chunk" instead of a Korean word in the Korean texts of the check page, the infographic and the documents
- Stop treating a request as sensitive when only the Decider's model choice is below the confidence threshold, so web search is attached to it

### Removed

- Remove the ECS Fargate service, the Terraform-managed ALB and the NLB of the wake API

[Unreleased]: https://github.com/whchoi98/ow-on-gpu/compare/v1.3.0...HEAD
[1.3.0]: https://github.com/whchoi98/ow-on-gpu/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/whchoi98/ow-on-gpu/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/whchoi98/ow-on-gpu/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/whchoi98/ow-on-gpu/releases/tag/v1.0.0

---

<a id="korean"></a>

# 한국어

이 프로젝트의 모든 주요 변경 사항은 이 파일에 기록됩니다.
이 문서는 [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)를 기반으로 하며,
[Semantic Versioning](https://semver.org/spec/v2.0.0.html)을 따릅니다.

## [Unreleased]

## [1.3.0] - 2026-12-13

### Added

- 로그인 화면에서 `@` 없는 짧은 ID 입력 지원. 사용자 풀이 이메일 형식의 ID만 받으므로 Cognito에는 `<ID>@example.com`으로 전송

## [1.2.0] - 2026-12-06

### Added

- Gemma에 MTP assistant를 붙인 구성과 NVFP4 체크포인트 구성의 S1 비교 측정, 두 모델의 로더 동시성 64 가중치 로드 비교 측정 추가(`docs/08-results.md`)

### Changed

- Decider를 g6e.xlarge 노드 1대의 Strands Decider v2 12B(`strands-decider-12B-gemma4-v2-2611`)로 교체. 이미지는 업스트림 v0.4.0의 Dockerfile을 `k8s/decider/install.sh`로 빌드(ADR-002)
- 모델 적재 Job이 저장소 3개를 올리도록 변경. Decider v2 체크포인트는 가중치를 모두 담고 있어 v1 체크포인트와 그 기반 모델을 올리지 않음
- 화면, 인포그래픽, 블로그 원고 3편의 Decider 이름, 노드, 측정값을 v2 값으로 변경
- 새 Decider 노드의 가격을 반영해 고정 비용 추정을 시간당 약 11.35달러로 변경
- 모델 적재 Job을 system NodePool 대신 Public 서브넷의 전용 NodePool `model-sync`에서 실행하도록 변경. Hugging Face에서 받는 트래픽이 NAT 게이트웨이를 지나지 않고 S3 업로드는 S3 게이트웨이 엔드포인트를 사용(ADR-003)
- Gemma의 KV 캐시를 `--gpu-memory-utilization 0.90` 대신 `--kv-cache-memory-bytes`로 7.15GiB에 고정
- 화면과 인포그래픽에 적재 Job의 NodePool과 고정한 Gemma KV 캐시를 반영

### Removed

- 블로그 원고 3편의 작업 폴더를 저장소에서 제거. 원고는 저장소 밖에서 관리

### Fixed

- 로그인 화면의 비밀번호 입력창에 가림 문자가 보이지 않던 문제 수정. 나눔스퀘어OTF의 `@font-face`에 글꼴이 그리는 글자만 담은 `unicode-range`를 넣어 `•`, 한자, 글꼴이 비워 둔 한글 음절을 대체 글꼴이 그리도록 변경

## [1.1.0] - 2026-11-17

### Changed

- API 호출 보기의 지도 아래에 지금 단계 하나가 아닌 여덟 단계의 설명을 모두 두도록 변경

## [1.0.0] - 2026-11-17

### Added

- g6e.4xlarge 노드에서 서빙하기 위한 EKS 클러스터, Karpenter NodePool, S3 모델 버킷 추가
- 서빙 파드가 S3에서만 읽도록 Hugging Face의 모델 가중치를 S3에 적재하는 Job 추가
- S3에서 compile 캐시를 복원하는 Gemma 4 31B와 Qwen3.8-27B의 vLLM v0.33.0 Deployment 추가
- 모델마다 InferencePool과 엔드포인트 선택기를 둔 추론 게이트웨이 추가
- 게이트웨이 경로 `/decide` 뒤의 Strands Decider 2B 서비스 추가
- Qwen의 sleep 일정과 깨우기 API 추가
- Cognito 로그인, 경로 결정 규칙, 주문 조회 도구, SSE 전달을 갖춘 BFF 추가
- 요청, 대화, 성능 평가, 경로 판단, 상태, 구조 보기가 있는 확인용 페이지 추가
- Amazon Managed Service for Prometheus로의 지표 수집과 서빙 대시보드 추가
- 콜드 스타트, sleep 복귀, 구간별 TTFT, SLO 하 처리량, 우선순위 측정 스크립트 추가
- Amazon Bedrock AgentCore Web Search를 부르고 출처에 번호를 붙이는 웹 검색 도구 추가
- 확인용 페이지에 API 호출 보기, 구축 과정 보기, 한영 전환 추가
- 요청 헤더 `x-lang`으로 고르는 BFF의 영어 문구 추가
- 기본값으로 보낸 요청을 알리는 응답 헤더 `x-bff-search`의 `fallback` 값 추가
- 계정 ID, ARN, CloudFront 주소 같은 환경 식별 값이 커밋에 들어가지 않도록 `scripts/mask-identifiers.py`와 커밋 전 검사 추가

### Changed

- BFF를 ECS Fargate에서 AWS Load Balancer Controller가 만든 ALB 뒤의 Graviton NodePool EKS 파드로 이전
- Qwen 노드를 Spot에서 On-Demand로 변경
- 클러스터 웹훅이 붙이는 자동 계측을 BFF 파드가 받지 않도록 변경
- 환경별 값이 든 파일 다섯 개 대신 자리 표시만 든 `*.example` 파일을 추적하도록 변경
- 확인용 페이지, 인포그래픽, 문서의 한국어 문구에서 스트리밍 전송 단위를 "조각" 대신 "Chunk"로 표기하도록 변경
- Decider의 모델 선택 신뢰도만 기준보다 낮은 요청은 민감 정보 요청으로 다루지 않고 웹 검색을 붙이도록 변경

### Removed

- ECS Fargate 서비스, Terraform이 만든 ALB, 깨우기 API의 NLB 제거

[Unreleased]: https://github.com/whchoi98/ow-on-gpu/compare/v1.3.0...HEAD
[1.3.0]: https://github.com/whchoi98/ow-on-gpu/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/whchoi98/ow-on-gpu/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/whchoi98/ow-on-gpu/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/whchoi98/ow-on-gpu/releases/tag/v1.0.0
