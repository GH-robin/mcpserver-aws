# mcpserver-aws

The same **MCP server** (sentiment analysis) and **custom smolagents agent** as [mcpserver-azure](https://github.com/GH-robin/mcpserver-azure), redeployed on AWS: **Amazon ECS Express Mode (Fargate)**, **Amazon Bedrock** (`openai.gpt-oss-120b`, the same model as the original Hugging Face course) and an **ALB + Cognito** sign-in. The server code is unchanged. The client changed only three environment variables.

Built entirely in the browser (GitHub Codespaces + AWS console), October 2026.

## Architecture

```mermaid
flowchart LR
    U[User] --> H1[Claude.ai<br/>custom connector]
    U -- Cognito sign-in --> ALB
    H1 -- Streamable HTTP --> ALB[Shared ALB<br/>HTTPS, host-header routing]
    ALB --> S[mcp-sentiment<br/>ECS Express / Fargate]
    ALB --> C[mcp-client<br/>ECS Express / Fargate]
    C -- Streamable HTTP --> S
    C -- OpenAI-compatible /v1 --> L[Amazon Bedrock<br/>openai.gpt-oss-120b]
    SM[Secrets Manager] --> C
    D[Codespaces] -- docker push --> R[Amazon ECR] --> S & C
```

## Results

Claude.ai and the custom agent returned values identical to the Hugging Face and Azure versions (for example 0.46 / 0.68 / positive). The agent also kept conversation memory across turns: it explained all four previous results in Japanese.

## Azure vs AWS

| | Azure | AWS |
|---|---|---|
| Runtime | Container Apps, scale 0–1 | ECS Express Mode, tasks 1/1 (**no scale to zero**) |
| Registry auth | ACR admin user | Task execution role (IAM) |
| LLM | Foundry `gpt-4.1-mini` | Bedrock `openai.gpt-oss-120b` (OpenAI-compatible `bedrock-mantle` endpoint) |
| Key storage | Container Apps secret | Secrets Manager + `GetSecretValue` on the execution role |
| Client auth | Built-in auth (Entra ID), one toggle | Cognito **authenticate action on the client's ALB listener rule only** |
| Cleanup | Delete the resource group | Reverse-order deletion, verified with Tag Editor (`Project=mcp`) |

## Decisions and lessons

- **Service choice from current facts:** App Runner, the closest equivalent to Container Apps, stopped accepting new customers on 2026-04-30. ECS Express Mode is AWS's recommended replacement and provisions an HTTPS URL from just an image and two roles.
- **Azure lessons applied up front:** `FORWARDED_ALLOW_IPS=*` went into the Dockerfile from the start, because the ALB terminates TLS just like Container Apps. The `307 → https://` redirect was confirmed with curl before connecting Claude.ai. There was no repeat of the Azure connection failure.
- **Authentication scoped per service:** Cognito was added only to the client's host-header rule on the shared ALB. The server's rule stays open because Claude.ai connects without authentication.
- **Keyless CLI in Codespaces:** `aws login --remote` reuses the console session, so no access keys are needed.
- **Cost:** with no scale to zero, the ALB and Fargate tasks are billed while idle. The environment was torn down right after testing, and Tag Editor confirmed nothing was left.

**Possible improvements:** use `AmazonBedrockModel` with the task role instead of a Bedrock API key, and protect the MCP server with OAuth.
