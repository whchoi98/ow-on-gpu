# ADR-003: Run the model-sync Job on a public-subnet node so that Hugging Face downloads bypass the NAT gateways

<a href="#english"><img src="https://img.shields.io/badge/lang-English-blue.svg" alt="English"></a>
<a href="#korean"><img src="https://img.shields.io/badge/lang-한국어-red.svg" alt="Korean"></a>

---

<a id="english"></a>

# English

## Status
Accepted (2026-12-05)

## Context
The model-sync Job streams checkpoint files from Hugging Face into the model bucket. Until 2026-12-05 it ran on the `system` NodePool in the Private subnets. The download from Hugging Face left through a NAT gateway, and the upload to S3 went through the S3 gateway endpoint.

A NAT gateway in Seoul costs 0.059 USD per GB processed and 0.059 USD per gateway-hour (Price List API, queried 2026-12-05). The two runs so far (2026-11-14 and 2026-11-24) fetched 98.9 GB from Hugging Face, which is 5.8 USD of data processing. Over the 22 days since they were created, the four NAT gateways received 226.1 GB from the internet and sent 61.2 GB (CloudWatch, `AWS/NATGateway`).

The S3 gateway endpoint carries S3 traffic of the same Region only, so it cannot carry the Hugging Face download. It is attached to all twelve route tables of the VPC, the Public ones included. The request was to fetch from Hugging Face without the NAT gateways.

## Options Considered

### Option 1: A dedicated NodePool in the Public subnets
- **Pros**: The download leaves through the internet gateway, so no NAT data processing is charged. The upload still uses the S3 gateway endpoint. No change to the VPC stack or to Terraform. Every other workload stays in the Private subnets.
- **Cons**: A node with a public IP exists while the Job runs. One more NodePool and EC2NodeClass to keep. A public IPv4 address costs 0.005 USD per hour. The saving is 0.059 USD per GB of checkpoint, which is small.

### Option 2: Remove the NAT gateways
- **Pros**: Removes the hourly charge of four gateways, about 172 USD per month, as well as the data processing.
- **Cons**: Every path that leaves through NAT today needs a replacement, among them the vLLM image pulls from Docker Hub, the AgentCore Web Search calls to us-east-1 from the BFF, and the remote write to Amazon Managed Service for Prometheus. This is a far larger change than the request.

### Option 3: AWS Storage Gateway
- **Pros**: None for this path.
- **Cons**: The service connects file, volume and tape clients to S3. It does not provide a path to Hugging Face.

### Option 4: Leave the infrastructure and document the cost
- **Pros**: No change.
- **Cons**: The download keeps going through NAT.

## Decision
Option 1. The NodePool and EC2NodeClass `model-sync` (`k8s/model-sync`) launch one 8 vCPU On-Demand node in a Public subnet of eks-vpc with a public IP. The EC2NodeClass selects the subnets by the two tags the CDK stack sets (`aws:cloudformation:stack-name: EksVpcStack` and `aws-cdk:subnet-type: Public`). The NodePool carries the taint `ow-on-gpu/model-sync`, a limit of 8 vCPU, and is reclaimed five minutes after it is empty. The Job selects this NodePool and tolerates the taint.

## Consequences

### Positive
- Verified on 2026-12-05 (`results/2026-12-05-model-sync-public-subnet`). The Job ran on a c7i-flex.2xlarge in a Public subnet and finished in 70 seconds. All 45 objects were already in the bucket, so it skipped them and matched the expected counts and sizes.
- A one-off pod on the same node saw an egress address equal to the node's public IP and different from the addresses of all four NAT gateways. The route table of that subnet sends the default route to the internet gateway and the S3 prefix list to the gateway endpoint, and has no NAT route.
- The inbound rules of the node security group refer to security groups only, so the public IP opens no port to the internet.

### Negative
- The saving has not been observed on a real transfer, because nothing needed fetching. It applies from the next sync, at 0.059 USD per GB.
- The AMI alias is pinned in one more EC2NodeClass.
- The NAT gateways still carry the rest. On 2026-11-14 they received 161.6 GB, of which 74.9 GB was the model sync. Most of the remainder is presumed to be the vLLM image (9.1 GiB compressed), which each new node pulls from Docker Hub. That was not part of this decision.

## References
- `k8s/model-sync/nodepool.yaml`, `jobs/model-sync/job.yaml`, `jobs/model-sync/README.md`
- `results/2026-12-05-model-sync-public-subnet`

---

<a id="korean"></a>

# 한국어

## 상태
승인 (2026-12-05)

## 배경
적재 Job(model-sync)은 Hugging Face의 체크포인트 파일을 받는 대로 모델 버킷에 올립니다. 2026-12-05까지는 Private 서브넷의 `system` NodePool에서 돌았습니다. Hugging Face에서 받는 트래픽은 NAT 게이트웨이로 나갔고, S3로 올리는 트래픽은 S3 게이트웨이 엔드포인트를 탔습니다.

서울 리전의 NAT 게이트웨이는 처리한 데이터 1GB에 0.059 USD, 게이트웨이 하나에 시간당 0.059 USD입니다(Price List API, 2026-12-05 조회). 지금까지 두 번(2026-11-14, 2026-11-24) 실행해 Hugging Face에서 98.9GB를 받았고, 데이터 처리 요금으로 5.8 USD입니다. NAT 게이트웨이 4개는 생성 뒤 22일 동안 인터넷에서 226.1GB를 받고 61.2GB를 보냈습니다(CloudWatch의 `AWS/NATGateway`).

S3 게이트웨이 엔드포인트는 같은 리전의 S3 트래픽만 실어 나르므로 Hugging Face에서 받는 구간을 대신하지 못합니다. 이 엔드포인트는 Public을 포함해 VPC의 라우팅 테이블 12개에 모두 연결되어 있습니다. 요청은 Hugging Face에서 받을 때 NAT 게이트웨이를 쓰지 않게 하는 것이었습니다.

## 검토한 옵션

### 옵션 1: Public 서브넷의 전용 NodePool
- **장점**: 다운로드가 인터넷 게이트웨이로 나가므로 NAT 데이터 처리 요금이 붙지 않습니다. 업로드는 지금처럼 S3 게이트웨이 엔드포인트를 탑니다. VPC 스택과 Terraform을 바꾸지 않습니다. 다른 워크로드는 모두 Private 서브넷에 남습니다.
- **단점**: Job이 도는 동안 퍼블릭 IP가 붙은 노드가 생깁니다. NodePool과 EC2NodeClass가 하나씩 늘어납니다. 퍼블릭 IPv4 주소는 시간당 0.005 USD입니다. 줄어드는 비용은 체크포인트 1GB당 0.059 USD로 작습니다.

### 옵션 2: NAT 게이트웨이를 없앰
- **장점**: 게이트웨이 4개의 시간 요금(월 172 USD쯤)과 데이터 처리 요금이 함께 없어집니다.
- **단점**: 지금 NAT로 나가는 경로를 모두 대체해야 합니다. Docker Hub의 vLLM 이미지 pull, BFF가 us-east-1의 AgentCore Web Search를 부르는 호출, Amazon Managed Service for Prometheus로의 원격 쓰기가 그 일부입니다. 요청보다 훨씬 큰 변경입니다.

### 옵션 3: AWS Storage Gateway
- **장점**: 이 경로에는 없습니다.
- **단점**: 이 서비스는 파일, 볼륨, 테이프 클라이언트를 S3에 잇는 용도입니다. Hugging Face로 나가는 경로가 되지 못합니다.

### 옵션 4: 인프라는 두고 비용만 문서에 적음
- **장점**: 바꾸는 것이 없습니다.
- **단점**: 다운로드가 계속 NAT를 지납니다.

## 결정
옵션 1입니다. NodePool과 EC2NodeClass `model-sync`(`k8s/model-sync`)가 eks-vpc의 Public 서브넷에 퍼블릭 IP가 붙은 8 vCPU On-Demand 노드 한 대를 띄웁니다. EC2NodeClass는 CDK 스택이 붙이는 태그 두 개(`aws:cloudformation:stack-name: EksVpcStack`, `aws-cdk:subnet-type: Public`)로 서브넷을 고릅니다. NodePool에는 taint `ow-on-gpu/model-sync`와 8 vCPU 한도를 두고, 비면 5분 뒤에 회수합니다. Job은 이 NodePool을 고르고 taint를 허용합니다.

## 영향

### 긍정적
- 2026-12-05에 확인했습니다(`results/2026-12-05-model-sync-public-subnet`). Job이 Public 서브넷의 c7i-flex.2xlarge에서 돌아 70초 만에 끝났습니다. 객체 45개가 이미 버킷에 있어 모두 건너뛰었고, 객체 수와 크기가 기대값과 일치했습니다.
- 같은 노드에 띄운 일회성 파드에서 본 출구 주소가 노드의 퍼블릭 IP와 같았고 NAT 게이트웨이 4개의 주소와는 달랐습니다. 그 서브넷의 라우팅 테이블은 기본 경로를 인터넷 게이트웨이로, S3 prefix list를 게이트웨이 엔드포인트로 보내고 NAT 경로가 없습니다.
- 노드 보안 그룹의 인바운드 규칙은 보안 그룹 참조뿐이어서, 퍼블릭 IP가 붙어도 인터넷에 열리는 포트가 없습니다.

### 부정적
- 받을 파일이 없어서 실제 전송에서 줄어든 비용은 확인하지 못했습니다. 다음 적재부터 1GB당 0.059 USD가 줄어듭니다.
- AMI alias를 고정한 EC2NodeClass가 하나 늘었습니다.
- 나머지 트래픽은 계속 NAT 게이트웨이를 지납니다. 2026-11-14에 NAT 게이트웨이가 받은 161.6GB 가운데 적재분은 74.9GB입니다. 나머지의 대부분은 새 노드마다 Docker Hub에서 받는 vLLM 이미지(압축 9.1GiB)로 추정합니다. 이 부분은 이번 결정에 넣지 않았습니다.

## 참고 자료
- `k8s/model-sync/nodepool.yaml`, `jobs/model-sync/job.yaml`, `jobs/model-sync/README.md`
- `results/2026-12-05-model-sync-public-subnet`
