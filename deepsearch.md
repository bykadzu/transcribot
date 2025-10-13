1. API Integration Details for Each Provider
1.1 OpenRouter Integration (Unified Cloud API)
Authentication: Use your OpenRouter API key with a Bearer token header. For example, set Authorization: Bearer YOUR_API_KEY in the request headers
openrouter.ai
. No additional keys for specific models are needed (OpenRouter handles provider access under the hood). Endpoint & Request Format: The endpoint for chat completions is POST https://openrouter.ai/api/v1/chat/completions 
openrouter.ai
. The request JSON is almost identical to OpenAI’s Chat API. Include a "model" field to specify which model to use (using OpenRouter’s naming convention), and a "messages" array of chat messages
openrouter.ai
. For example:
{
  "model": "openai/gpt-3.5-turbo",
  "messages": [
    {"role": "user", "content": "Your input text here"}
  ]
}
OpenRouter’s model naming uses a prefix for the provider. For instance, use "openai/gpt-4" to access OpenAI’s GPT-4 via OpenRouter, or "anthropic/claude-2" for Anthropic’s Claude 2. OpenRouter provides a unified model list across providers – you can call GET /api/v1/models to retrieve available model IDs
openrouter.ai
openrouter.ai
. Choose the model string from that list (e.g. "openai/gpt-3.5-turbo" as in the example above). If you omit the "model" field, OpenRouter will use your default model, but it’s best to specify it explicitly
openrouter.ai
. Response Format: The OpenRouter response mirrors OpenAI’s format. On success, you receive JSON containing an "id", "object": "chat.completion", the model name, and a "choices" list with the assistant’s reply. Each choice has a "message" object with role: "assistant" and the content string (the generated text)
openrouter.ai
openrouter.ai
. For example:
{
  "id": "gen-12345",
  "model": "openai/gpt-3.5-turbo",
  "provider": "OpenAI",
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Corrected text here."
      },
      "finish_reason": "stop",
      "index": 0
    }
  ],
  "usage": {
    "prompt_tokens": 14,
    "completion_tokens": 163,
    "total_tokens": 177
  }
}
You can extract the generated text with something like: result_text = response_json["choices"][0]["message"]["content"]. Usage data (prompt/completion token counts) is included if you request it
openrouter.ai
. Advanced Options: OpenRouter supports all OpenAI-style parameters (e.g. temperature, max_tokens, etc.) in the request JSON
openrouter.ai
openrouter.ai
. It also has some OpenRouter-specific fields like "transforms" or routing preferences, but these aren’t needed for basic use
openrouter.ai
openrouter.ai
. You can enable streaming by including "stream": true in the request – the API will then send incremental updates similar to OpenAI’s streaming (Server-Sent Events)
openrouter.ai
. Initially, you may use non-streaming for simplicity. Rate Limits & Costs: OpenRouter imposes global rate limits on your account (making more API keys doesn’t bypass this)
openrouter.ai
. Free model variants (model IDs ending in :free) have specific limits (e.g. 20 requests/minute, and daily caps)
openrouter.ai
. If you exceed free limits or run out of credits, you may get HTTP 402 errors (payment required)
openrouter.ai
. You can check your remaining credits and limits by calling GET https://openrouter.ai/api/v1/key with your auth header
openrouter.ai
 – it returns a JSON with limit_remaining and usage stats
openrouter.ai
. In terms of cost, OpenRouter uses a credit system. Each model has a credit cost per token (for example, OpenAI models might charge credits roughly equivalent to OpenAI’s USD pricing)
openrouter.ai
. Be mindful of token usage to avoid exhausting your credit; the usage field in responses (shown above) helps you track token counts. Error Handling: OpenRouter will return errors in a similar JSON format to OpenAI’s. A 401 status means your OpenRouter API key is invalid or missing. A 429 indicates too many requests (rate limit) – the error message will clarify if you hit a global rate limit. A 402 error means insufficient credits on your OpenRouter account (the response will say your credit balance is negative or quota exceeded
openrouter.ai
). Always check response.status_code and handle non-200 codes by surfacing a user-friendly message (e.g. “OpenRouter: Rate limit exceeded” or “OpenRouter API key invalid”). The error field in the JSON (if provided) will contain a message. For example, an invalid key might produce an error like OpenAI’s (since OpenRouter proxies OpenAI): "message": "Incorrect API key provided", "code": "invalid_api_key"
reddit.com
. Handle JSON parse errors as well in case of unexpected HTML (if a Cloudflare protection page is served on errors).
1.2 OpenAI Integration (Direct OpenAI API)
Authentication: Use your OpenAI API secret key. No username/password – just include the API key in the Authorization header as Bearer <YOUR_OPENAI_KEY>
openrouter.ai
. (OpenAI’s keys start with sk-...). No additional auth params are needed unless you have a specific organization ID (in which case you can set an OpenAI-Organization header, but that’s optional for most users). Endpoint & Request: The endpoint for chat completions is POST https://api.openai.com/v1/chat/completions. The request JSON must include the model and a messages list. OpenAI’s chat models expect a conversation format
learn.microsoft.com
learn.microsoft.com
. Typically you provide one "user" message containing the transcription text (and optionally a "system" message with instructions – see Prompt Engineering below). For example:
{
  "model": "gpt-3.5-turbo",
  "messages": [
    {"role": "system", "content": "You are an assistant that corrects grammar... (instructions)"},
    {"role": "user", "content": "<full transcription text here>"}
  ],
  "temperature": 0.0,
  "max_tokens": 2048
}
OpenAI expects roles to be one of "system", "user", "assistant" (and "function" in newer function-calling cases). Use the system role for your editing instructions/prompt, and the user role for the actual text to correct. The models will then return an "assistant" message with the corrected text. The messages array format is illustrated in OpenAI’s docs
learn.microsoft.com
. Model Selection: For grammar correction, GPT-3.5-Turbo is a good default (fast and cost-effective). You can allow the user to choose models; common options: "gpt-3.5-turbo" (4K context), "gpt-3.5-turbo-16k" (~16K context for longer text), or "gpt-4" (8K context) and if available "gpt-4-32k" (32K context)
community.openai.com
community.openai.com
. Note that GPT-4 is more capable but significantly slower and more expensive, and access might be restricted. If a user selects a model they don’t have access to (e.g. GPT-4 without OpenAI enabling it), the API will return an error like “The model: gpt-4 does not exist or you do not have access to it.”
community.openai.com
. Handle this by informing the user they may not have access to that model. Also, check the text length against the model’s context limit (e.g. ~4096 tokens for 3.5-turbo, ~8192 for GPT-4 standard) – if the transcription is too long, you’ll need to chunk it (discussed later) or use a model with a larger context. Response Format: The OpenAI response JSON will look like:
{
  "id": "chatcmpl-abc123",
  "object": "chat.completion",
  "created": 1698892410,
  "model": "gpt-3.5-turbo-0613",
  "usage": {
    "prompt_tokens": 1000,
    "completion_tokens": 50,
    "total_tokens": 1050
  },
  "choices": [
    {
      "index": 0,
      "finish_reason": "stop",
      "message": {
        "role": "assistant",
        "content": "Corrected transcript text here.",
        "function_call": null
      }
    }
  ]
}
This is very similar to OpenRouter’s format. Extract the assistant text with resp["choices"][0]["message"]["content"]. The finish_reason will be "stop" when the generation ended normally, or "length" if it stopped because it hit your max_tokens limit or the model’s context limit
learn.microsoft.com
. Always specify a reasonable max_tokens in the request to control the length of the output; for a pure correction task, you can set max_tokens to something like the length of the input plus a buffer (the model ideally should output text of similar length to input, but it might occasionally add words, so give some slack). OpenAI will also return token usage counts, which you can use to display cost or for logging
learn.microsoft.com
learn.microsoft.com
. Rate Limiting: The OpenAI API has rate limits that depend on your account and the model. For example, a typical developer account might allow a certain number of requests per minute and tokens per minute for each model (OpenAI documents specific values in their rate limit guide). For instance, GPT-3.5-Turbo might allow ~3,000–10,000 tokens/minute by default, and GPT-4 might have lower limits (e.g. 200–500 tokens/minute and a few requests/minute for new accounts). These limits can increase if you apply for rate limit raises. The API will return HTTP 429 Too Many Requests if you hit these limits. The error message for rate limits might say “You exceeded your current quota, please check your plan and billing details.” or “Rate limit reached for requests”. If you encounter a 429, you should implement a retry with backoff (described in Implementation Patterns below). Also monitor X-Ratelimit-Reset headers if provided (OpenAI may include headers indicating when you can retry, though in practice the error message and a short delay suffice). Cost Considerations: Editing an entire transcription can be token-intensive. OpenAI charges per 1,000 tokens. As of 2025, GPT-3.5-Turbo costs around $0.002 per 1K tokens (prompt + output), and GPT-4 is about $0.03 (prompt) to $0.06 (output) per 1K tokens
postman.com
. If your transcription is, say, 5,000 words (~7500 tokens), using GPT-3.5 might cost on the order of a couple of cents, whereas GPT-4 would be significantly more. Provide feedback to users about token usage or an estimate of cost if possible. At minimum, ensure they know using GPT-4 will consume more credits. You can use the usage info from the API response to show “Used X tokens (~$Y)” after a run. Error Handling: Common OpenAI errors to handle:
401 Unauthorized: If the API key is missing or incorrect. The JSON error will have "code": "invalid_api_key" or a message “Incorrect API key provided”
reddit.com
. Prompt the user to check their API key.
429 Too Many Requests / Quota Exceeded: As discussed, handle by informing user of rate limit (and possibly automatically retry after a short pause, if implementing retries). Example message: “Rate limit reached” or “You’ve exceeded your OpenAI quota.”
400 Bad Request: This can happen if the input is malformed or too large. For instance, if the combined input message tokens exceed the model’s context, OpenAI returns an error about context length. If you see an error like “maximum context length is X tokens” you should automatically fall back to chunking the input. Another 400 error occurs if required fields are missing or types are wrong – double-check your JSON structure if you get a generic 400.
404 / model_not_found: If the model name is invalid or you don’t have access. The error message will say the model doesn’t exist or you lack access
community.openai.com
. In this case, prompt the user to select a different model or obtain access.
500 / 503 Server Errors: Occasionally OpenAI might have an outage or the request fails internally. You should catch these and either retry or show a “OpenAI service is currently unavailable, please try again later.”
All error responses from OpenAI come as JSON with an "error" key containing details. For example:
{ "error": { 
    "message": "You exceeded your current quota, please check your plan and billing details.", 
    "type": "insufficient_quota", 
    "code": null 
} }
Be sure to handle exceptions from the HTTP library as well (network errors, timeouts). Streaming Support: OpenAI’s chat endpoint supports streaming results (via SSE). If you set stream: true in your request JSON, the response will be a stream of chunks rather than one final JSON. Each chunk will be a JSON with a partial "delta" (for example, first chunk might contain {"role":"assistant"} or part of the first sentence) until a "finish_reason": "stop" chunk. Implementing streaming in your app could let you show the corrected text as it’s being generated (useful for very long outputs). This is more complex (you have to read the response iteratively). Initially, you can skip streaming and just wait for the final output. But if you want to implement it later, note that you’ll use something like requests.get(..., stream=True) and iterate over response.iter_lines() to collect chunks. Each line will begin with data: and contain a JSON snippet
postman.com
. You’ll need to concatenate the delta["content"] strings to build the full output. We’ll provide an example in the Code section.
1.3 Anthropic Claude Integration (Claude API via Anthropics)
Authentication: Claude’s API (by Anthropic) uses an API key as well, provided in a custom header. You must include X-API-Key: <YOUR_CLAUDE_API_KEY> on every request
docs.claude.com
docs.claude.com
. (Anthropic’s keys often start with sk-ant-...). There’s also a required version header: you must send anthropic-version: 2023-06-01 (or a newer date if updated) to specify which API version you’re using
docs.claude.com
. Also set Content-Type: application/json as usual. The Claude API does not use Bearer tokens; it specifically expects the x-api-key header. Endpoint & Request: The latest Claude API uses a chat-style endpoint similar to OpenAI. The endpoint is POST https://api.anthropic.com/v1/messages 
docs.claude.com
. (Anthropic also had a legacy completions endpoint, but they recommend the newer chat interface
datacamp.com
.) The request format uses a "messages" array of objects, each with a "role" and "content"
docs.claude.com
. Roles are "system", "user", or "assistant", analogous to OpenAI’s roles. In Anthropic’s documentation and examples, they often omit a system role and just use the first user message as the prompt, but a system role is supported in the latest API for instructions (Anthropic’s “system” acts like a high-level instruction). For safety, you can include your guidelines as a system message or as part of the user prompt. For example:
{
  "model": "claude-2", 
  "messages": [
    {"role": "system", "content": "You are a transcription assistant... (instructions)"},
    {"role": "user", "content": "<transcription text here>"}
  ],
  "max_tokens": 10000,
  "temperature": 0
}
Important fields:
model: The model ID to use. Anthropic uses names like "claude-2" (the 100k context version of Claude 2), "claude-instant-1.2" (a faster, smaller model with ~100k context), or newer Claude 3 family models. As of late 2024/2025, Claude 3 has variants Haiku, Sonnet, and Opus. These correspond to different sizes/capabilities: Claude 3 Haiku (fast, smaller, possibly ~16k or 100k context), Claude 3 Sonnet (medium, possibly 100k+ context), and Claude 3 Opus (largest, 200k context, with some early access up to 1M tokens)
en.wikipedia.org
en.wikipedia.org
. For example, Anthropic might designate them as "claude-3-opus" or similar – check their model list for exact IDs. In the Claude API, model naming sometimes includes version numbers, e.g. "claude-3.5-sonnet" etc. Ensure you use a model your key has access to. If unspecified, there may be a default (but it’s safer to specify).
max_tokens: The maximum tokens to generate in the output. This is similar to OpenAI’s parameter. Set it high enough to cover the expected length of the corrected transcription. Claude models often have large context windows (100k+ tokens), so you can set a high limit if needed (though in practice, the corrected output won’t exceed the input length by much).
temperature, top_p, etc.: Anthropic supports these sampling parameters too. For deterministic editing, use temperature: 0 (or a very low value) to minimize random changes.
Response Format: Anthropic’s response JSON has some differences from OpenAI. A successful response to /v1/messages will return one message object (Claude’s completion) rather than a list of choices. For example:
{
  "id": "msg-XYZ123",
  "model": "claude-2",
  "role": "assistant",
  "content": [
    {"type": "text", "text": "Corrected transcript text here."}
  ],
  "stop_reason": "stop",
  "usage": {
    "input_tokens": 7500,
    "output_tokens": 7600
  }
}
Notably, the content is given as an array of segments, where each segment has a type (e.g. "text" or other types for future multimodal content) and a text field
docs.claude.com
. In most cases, you’ll see a single segment of type text, or multiple segments if the output was large or structured. To get the full output string, you need to concatenate all elements of the content array in order. For text correction, typically it’s just one segment containing the full corrected text. The reason it’s an array is to allow streaming and non-text data, but for our use-case just join them. For example:
resp = requests.post(url, headers=headers, json=payload)
data = resp.json()
corrected_text = "".join(segment["text"] for segment in data["content"] if segment.get("text"))
The usage field gives token counts for input and output
docs.claude.com
. Anthropic counts tokens in a similar way to OpenAI (1 token ≈ 4 chars for English). Claude models with 100k context can easily handle very long texts, but watch the output tokens count – if it equals your max_tokens, it means the output was truncated (Claude will stop if it hits the cap). In our case, that’s unlikely unless max_tokens was set too tight. The stop_reason will be "end_turn" or "stop" for a normal completion
docs.claude.com
. Model-Specific Notes: Claude is known for its very large context window. Claude 2 and later can take extremely long inputs (e.g. ~75,000 words or more). This is a huge advantage for transcriptions – you might not need to chunk at all if using Claude, as it can ingest the entire text in one go and return the corrected version. If a user selects Claude and their text is, say, 10,000 words (~ maybe 15k–20k tokens), it should work in one shot (Claude 2 supports 100k tokens input). Claude is also fairly fast even on large inputs (compared to GPT-4 with 32k). However, be mindful that sending a 100k-token request will incur a cost (Anthropic typically charges per million characters or per token – ensure the user has quota if using something like Claude-100k). Also note model availability: Claude’s API access might be restricted or invite-only depending on Anthropic’s policies. If the user’s key is not enabled for Claude 2 or Claude 3, they might get an error. A 401 or error message about “not allowed to access this model” should be caught and shown. Error Handling: Anthropic’s API errors:
Invalid API key: returns HTTP 401 with a message about invalid key. Make sure the x-api-key is correct and has the proper scope – Anthropic’s keys sometimes can be limited to certain organizations or prototypes.
Rate limits: Anthropic has a default throughput limit (for example, early Claude had ~100 requests per minute and some token per minute limits, though exact numbers aren’t public). If you exceed, you might get 429s. Implement a retry similar to OpenAI.
Model not found or access denied: a 403 or 404 if the model name is wrong or you don’t have access. For example, if you try claude-3-opus without being in the beta, you’ll get an error. Handle by informing the user.
Large input: If your request is too large (Anthropic docs mention a 32 MB request size limit
docs.claude.com
), you’ll get a 413 Request Entity Too Large (likely if you somehow exceeded even Claude’s huge context). In that case, fall back to chunking.
Timeout: If Anthropic’s API doesn’t respond within a timeout (you should set one on your HTTP request), treat it as failure with a message like “Claude is not responding, possibly due to high load.”
Anthropic’s error responses are JSON with an "error" key, similar to OpenAI. Always check for resp.status_code != 200 and handle gracefully.
Streaming: Claude’s API supports streaming as well, but via a different mechanism. If you set the "stream": true field in the request, Claude will send an SSE stream of partial message segments. The segments come in as event data that incrementally build the content array. For example, you’ll receive events with pieces of text (the content.parts as seen in some dev examples)
postman.com
. Implementing this is advanced; you’d open a streaming request and parse each SSE event. Initially, you can avoid streaming and just do one-shot. Given Claude’s speed with large contexts, the user likely won’t wait too long even for very large outputs (it’s quite optimized for long text). But if needed, streaming Claude could allow showing the text correction gradually.
1.4 Google Gemini Integration (Google’s PaLM/Gemini API)
Authentication: Google’s generative language API (which Gemini models use) requires an API key or OAuth credentials. Easiest is to use an API key from Google AI Studio (formerly MakerSuite)
mountkato.com
postman.com
. In Google AI Studio (ai.google.dev), you can generate an API key tied to your Google Cloud project. This key is a simple string (no secret prefix like OpenAI’s). You provide it either as a query parameter ?key=YOUR_KEY in the API URL or in an HTTP header X-Goog-Api-Key: YOUR_KEY
ai.google.dev
ai.google.dev
. Using the query param is straightforward for requests. (If you needed OAuth 2, you’d obtain a token and use Authorization: Bearer <token>, but for our use-case the API key is sufficient and simpler
postman.com
.) Make sure to keep this key safe; treat it like a secret (even though Google allows referrer restrictions on keys, assume it’s sensitive). Endpoint & Request: Google’s PaLM/Gemini API offers different methods for text and chat. For a transcription correction, we can use the text completion style endpoint (since we’ll feed a prompt and get a single completion). The endpoint is:
POST https://generativelanguage.googleapis.com/v1beta2/models/<model>:generateText?key=<API_KEY>
For example, if using Gemini Pro, the model might be models/gemini-1.0-pro (just as an illustrative ID – the actual model ID might be gemini-1, gemini-1-pro, or a versioned name; see below). Or if using an older PaLM model like text-bison-001 (PaLM 2), it would be models/text-bison-001. We will focus on Gemini. The JSON body for generateText should include a "prompt" and any parameters:
{
  "prompt": { "text": "<transcription text with instructions>" },
  "temperature": 0.0,
  "maxOutputTokens": 10240,
  "candidateCount": 1
}
Notice Google’s API uses a single text prompt string rather than role-based messages for the basic text generation call. That means you have to combine your instructions and the user text into one prompt string. For example, your prompt text might be: "Please correct the grammar and punctuation of the following transcription without changing the meaning:\n<TRANSCRIPTION_TEXT>". We’ll refine prompt wording in the Prompt Engineering section. There is also a chat-style method generateMessage that accepts structured messages (similar to system/user roles)
ai.google.dev
, but it’s in beta and mainly for multi-turn conversations. For our one-shot transformation, using generateText is simpler. Model Selection: Google’s Gemini family has tiers: Gemini Nano, Gemini Pro, and Gemini Ultra
cloud.google.com
cloud.google.com
. As of end of 2024, Gemini Pro (32k context) is generally available on Vertex AI and via the API, and Gemini Ultra (which has larger capabilities and context, possibly 128k or more) is in limited preview
cloud.google.com
. The model naming convention in the API is models/<baseModelId>-<version>. For example, one model ID might be models/gemini-1.5-pro-001 (this is hypothetical, but aligns with the pattern)
ai.google.dev
. Google’s documentation shows an example models/gemini-1.5-flash-001
ai.google.dev
 – likely “flash” was an internal name. You should retrieve the model name from Google’s API if possible: a call to GET https://generativelanguage.googleapis.com/v1beta2/models?key=YOUR_KEY will list models your key can access
ai.google.dev
. Alternatively, Google AI Studio’s UI will show available model IDs. In your app’s settings, you might default to “gemini-pro” and allow the user to specify if they have Ultra. Keep in mind Ultra might require whitelisting; if the user tries to use it without access, the API could return an error about access denied. Context Limit: Gemini Pro offers a 32k token context for text (roughly ~25,000 words input)
mountkato.com
. That should cover many transcriptions, but extremely long texts might exceed it. Gemini Ultra is expected to have a larger context (possibly 100k or more, being a top-tier model). If the user’s text is near 32k tokens, you may need to chunk or warn when using Pro. The API does provide a token counting method (countTextTokens) which can help estimate tokens of a given text with a given model
postman.com
. You might use that to decide chunking, but a simpler heuristic is dividing character count by ~4. If using Ultra or Nano (smaller model for edge devices, with presumably smaller context), adjust accordingly. Response Format: The generateText response will contain a list of candidate completions. For example:
{
  "candidates": [
    { "output": "Corrected transcript text here." }
  ],
  "filters": [], 
  "safetyFeedback": []
}
Each candidate has an output string which is the model’s full response
ai.google.dev
. We request only 1 candidate ("candidateCount": 1), so we’ll just take the first. Thus, parse with corrected_text = response_json["candidates"][0]["output"]. Google may also return safety filter information: filters (if the content was flagged and removed) and safetyFeedback which includes categories and block decisions. If the transcription contained content that violates the default safety settings, the API might return an empty output with a SafetyFeedback indicating it was unsafe. By default, Google’s models block certain content by category (hate speech, sexual, violent, etc. at certain thresholds)
mountkato.com
mountkato.com
. For a transcription, this could be an issue if the audio contained profanity or sensitive content – the model might refuse to output it even in corrected form. To handle this, Google’s API allows adjustable safety settings in the request. You can pass a safetySettings array to tune the blocking level for categories
mountkato.com
mountkato.com
 (e.g. BLOCK_NONE to disable filtering for certain categories). However, adjusting safety requires understanding the implications (and might require your app to be approved by Google if lowering defaults). Initially, you might simply catch cases where output is empty or clearly truncated due to filtering and inform the user (“Output was blocked by content filters”). If your target users are privacy-focused and may transcribe profanity or similar, consider exposing a setting to relax the filter (with caution and user agreement). Rate Limits & Quota: Google’s Generative Language API had a free quota (as of introduction: e.g. 1K requests/day and 60 requests/minute for free tier)
mountkato.com
. In AI Studio’s documentation, they mention 60 requests/minute for the free tier (which is quite generous compared to OpenAI’s free tier)
mountkato.com
. Ensure the user doesn’t go beyond this (though 60 req/min is plenty for an interactive app, unless they spam the button). If quota is exceeded, the API will return an error (likely 429 Too Many Requests or a 403 if daily quota is used up). The error JSON from Google typically contains an error status and message. For example, if your daily quota is exhausted, you might get:
{ "error": { "code": 429, "status": "RESOURCE_EXHAUSTED", "message": "Quota exceeded." } }
For invalid API key, you’ll get a 403 with "message": "API key not valid. Please pass a valid API key.". Your code should detect non-200 responses and show the error.message to the user. Error Handling: Summarizing Google-specific errors:
401/403 Unauthorized: API key missing or invalid, or possibly the model endpoint not enabled for your project. Check the key and that the model is allowed. (Gemini Ultra might give a permissions error if not whitelisted.)
400 Bad Request: If your JSON is malformed or a field is incorrect, or if the input text is empty. Also if you supply an invalid model name in the URL (you’ll get a 404 or 400 saying model not found).
413 Request Too Large: If the input text is beyond the model’s context or the total request size is huge. The error will indicate the content is too large. Implement chunking in this case.
429 Too Many Requests: Hit rate limit or quota. The error message and/or status will clarify (e.g. daily quota vs per-minute). Back off and inform user.
500/503: Internal errors or service unavailable. Possibly try again after a delay or ask user to try later.
Streaming: The Google API supports streaming as well, particularly for the chat methods. For generateText, there is an experimental streaming method (the Postman docs mention a “generate a text stream” option
postman.com
). It likely works by setting a stream flag or hitting a different endpoint. If enabled, the response would stream partial outputs (perhaps via chunked transfer encoding). However, official docs for streaming are not as straightforward as OpenAI’s. Initially, focus on non-streaming. If needed, you can use Google’s SDK which handles streaming. For example, the Python client library for PaLM can do streaming in the background. In a custom implementation, you would likely use the generateMessage method with a specific field to enable partial results. This is a more advanced scenario; given that Gemini Pro can handle large outputs relatively quickly, streaming might not be as critical. You can revisit streaming if you integrate more interactive uses (like a chatbot or very long real-time transformations).
1.5 LM Studio Integration (Local LLM via OpenAI-Compatible API)
Overview: LM Studio is a desktop application that can run local LLMs and exposes an API server with an OpenAI-compatible interface
lmstudio.ai
. This means you can use the same request format as OpenAI’s chat/completions API, but hit your local server instead of OpenAI. This is perfect for users who want to avoid cloud services and keep transcription data local. Launching the API Server: In LM Studio, there is a Developer / API mode. The user needs to launch LM Studio and load a model (e.g. a Llama 2 13B, GPT4All model, etc.), then enable the API server. By default, LM Studio’s OpenAI-compatible server runs on http://localhost:1234 (port 1234, loopback)
lmstudio.ai
. This can be configured in LM Studio’s settings (check the Developer tab for the actual port; 1234 is common as per docs). The server can also be set to listen on your network, but for our case, assume local. Making Requests: Instead of calling api.openai.com, you will call the LM Studio URL. For example:
POST http://localhost:1234/v1/chat/completions
Content-Type: application/json
No auth headers are needed (LM Studio doesn’t require an API key by default for local access, though it’s wise to ensure it’s not exposed to the internet). The JSON body should be the same format you would send to OpenAI. For instance:
{
  "model": "openai/gpt-oss-20b",
  "messages": [
    {"role": "system", "content": "Fix grammar and punctuation..."},
    {"role": "user", "content": "<transcription text here>"}
  ],
  "temperature": 0.1,
  "max_tokens": 2048
}
Model Identifier: The tricky part is the "model" field. LM Studio will only accept requests for a model that is currently loaded in the app. You can retrieve the loaded model’s identifier by calling GET http://localhost:1234/v1/models 
lmstudio.ai
. The response will list models that are ready to use. For example, if you loaded a model called “GPT4All-13B-snoozy”, the ID might appear as "gpt4all-13b-snoozy" or similar. In LM Studio’s examples, they sometimes prefix model IDs with a provider name. For instance, they show "openai/gpt-oss-20b"
lmstudio.ai
. Here gpt-oss-20b is an open-source GPT-2 20B model wrapped to appear like an OpenAI model. The prefix “openai/” is just part of the ID string. In practice, after loading a model, LM Studio usually displays the exact ID to use. If not, use the GET /v1/models call to fetch it. In your app’s settings, you might have the user specify the local model name or even query the API to populate a dropdown of local models. For simplicity, you can store one configured local model name. If the user changes models in LM Studio, they should update it in your app. Response Format: LM Studio’s OpenAI-compatible API will return responses identical to OpenAI’s JSON structure
lmstudio.ai
. For a chat completion, you’ll get an object with choices[0].message.content, etc. It’s meant to be a drop-in replacement. One minor difference: LM Studio also supports some OpenAI endpoints that OpenAI itself deprecated, like /v1/completions and a custom /v1/responses endpoint for advanced usage
lmstudio.ai
. But for chat, stick to /v1/chat/completions. The content of the response (the corrected text) will be in the same place. You should handle it as you do OpenAI’s. LM Studio populates the model field in the response with the model’s ID or an alias, and may include usage if the model’s backend provides it (not all local inference engines count tokens, but some do). If usage is missing or zeros, that’s normal for local. You might implement your own token counting for local if desired. Performance & Limitations: Local models vary widely in capability and context length. Many popular 7B-13B models have 4k or 8k token context. Newer ones (like Llama2 70B or Mistral 7B) might do 16k with finetuning. Users should be aware that a local model might not handle a 10k-word transcription all at once if its context is smaller. Your app could warn or automatically chunk input when using local if needed. Speed is another factor: running a 13B model on CPU can be slow (multiple seconds per hundred tokens). If the transcription is large, it could take minutes to process on modest hardware. Therefore, implement a progress indicator for local runs (even more so than cloud) and consider allowing the user to cancel. We’ll discuss cancellation in UX, but essentially if the thread running the local inference is taking too long, the user might hit a “Cancel” button. You’ll need to handle that (perhaps by simply dropping the result when it arrives). Timeouts: When calling the local endpoint via requests, by default it may hang until completion. It’s wise to set a generous timeout (but not infinite) on the request. For example, you might set timeout=300 seconds (5 minutes) for a large job. This prevents the app from hanging indefinitely if something goes wrong. If the timeout is reached, you can abort and inform the user it took too long. Alternatively, since you’re doing this in a background thread, you could let it run without a strict timeout and rely on the user’s cancel action. However, setting some upper bound is good practice to avoid orphan threads. Error Handling: Common issues with local integration:
Connection Error: If LM Studio isn’t running or the port is wrong, the HTTP request will fail (connection refused). Catch requests.ConnectionError and prompt the user to start LM Studio (e.g. “Could not connect to LM Studio on localhost:1234. Please ensure LM Studio is running and the API server is enabled.”). You might also implement a quick connectivity test on app startup (try GET /v1/models once).
Model not loaded: If the user’s request specifies a model that isn’t currently available, LM Studio might return an error JSON like an OpenAI model error. Possibly a 400 with "error": {"message": "The model <name> does not exist"} akin to OpenAI’s error for bad model names. In our testing example, if you send a request with "model": "gpt-4" to LM Studio, it will immediately respond with an error complaining the model isn’t available. So, ensure the model name matches or catch this and inform the user to load the model or correct the name.
Invalid requests: If your JSON is wrong, LM Studio might not handle it gracefully or could throw an error. Since it tries to mimic OpenAI, it might return a similar 400 error. Double-check your payload format when debugging local calls.
Inference errors: If the model itself errors out (some local backends might crash on certain inputs or run out of memory), you might not get a clean JSON response. If the requests.post throws or returns non-JSON, handle that (e.g. treat it as a runtime failure: “Local model error – check LM Studio logs”).
Slow response: Not exactly an error, but user impatience is a factor. We address cancellation in UX, but essentially consider an extremely slow response as a scenario to handle (maybe offer to abort after X seconds).
Streaming: LM Studio does support streaming tokens as well. In fact, their /v1/chat/completions endpoint can stream results if you set "stream": true in the request (just like OpenAI)
lmstudio.ai
. It will send events like response.delta etc. If you wanted, you could tap into this to show a live update of the text being corrected as the local model generates it. This could be useful given local models can be slow – seeing partial output is reassuring to the user. However, implementing this requires parsing their SSE events which have a slightly different schema (LM Studio sends events like response.output_text.delta for new tokens)
lmstudio.ai
. You can leave streaming for a future improvement. Initially, treat it as a normal call and wait for full completion. Summary: Integrating LM Studio essentially means: treat it like OpenAI but with a different base URL and handle the case where the service might not be available or is slow. Provide a way for the user to input the LM Studio base URL and port in settings (default to http://localhost:1234/v1). Also store the model ID they want to use for Magic Wand (or potentially allow selecting from loaded models by querying /v1/models). Because this is all local, there’s no additional cost or rate limit (beyond the user’s hardware limitations). This is appealing for privacy – you might want to clearly indicate “(Running locally via LM Studio)” in the UI when that provider is selected, so the user knows the data isn’t leaving their machine.
2. Python Implementation Patterns
To ensure the Magic Wand feature is responsive and robust in a desktop GUI app, consider these implementation patterns and best practices:
2.1 Synchronous Requests in Background Threads
Given that WisperFlow is a CustomTkinter (Tkinter) application, it runs a single main UI thread. Never call a blocking API request on the main thread, or the GUI will freeze until it completes. Instead, use Python’s threading.Thread to offload the network call to a background thread, then have that thread safely hand results back to the main thread. This pattern is already used in the app (e.g. at line 3619 in main.py where transcription runs on a daemon thread). We will emulate that for Magic Wand. Example:
import threading

def run_magic_wand(self):
    # Disable UI elements (e.g., MagicWand button) to prevent multiple clicks
    self.magic_button.configure(state="disabled")
    threading.Thread(target=self._magic_wand_worker, daemon=True).start()

def _magic_wand_worker(self):
    text = self.get_transcription_text()  # fetch text from UI
    provider = self.settings.get("ai_provider")
    try:
        if provider == "openai":
            result = call_openai_api(text)
        elif provider == "anthropic":
            result = call_claude_api(text)
        elif provider == "openrouter":
            result = call_openrouter_api(text)
        elif provider == "google":
            result = call_gemini_api(text)
        elif provider == "local":
            result = call_local_api(text)
        else:
            raise Exception("No AI provider selected.")
    except Exception as e:
        # Pass the exception message to the UI thread to show error
        self.after(0, self._magic_wand_failed, str(e))
        return
    # Hand off the successful result to the main thread for UI update
    self.after(0, self._magic_wand_complete, result)
In this pseudocode, call_openai_api etc. are helper functions that perform the HTTP request and return the corrected text (or raise an exception on error). We start the thread as daemon so it won’t prevent app exit. Inside _magic_wand_worker, we wrap in a try/except to catch exceptions (like HTTP errors or JSON parsing issues) and then use self.after(0, ...) to schedule a callback on the main thread. Tkinter’s after method is thread-safe and is the usual way to funnel results back to the GUI thread. In the callback (like _magic_wand_complete), you would update the text widget with the corrected text and re-enable the UI controls, etc. If an error happened, _magic_wand_failed could show a message box or status label with the error text, and also re-enable the button. Using threading.Thread is simple and fits well since the app already uses it. An alternative is Python’s asyncio with aiohttp or httpx to make async requests, but integrating asyncio with Tkinter’s loop can be complex. Sticking to threads + synchronous requests calls is perfectly fine for a desktop app. The number of simultaneous threads will be low (the user likely won’t trigger dozens of Magic Wand operations in parallel). Just be careful to avoid shared mutable state between threads (each thread should mostly do I/O and local processing, then return a result).
2.2 Using the requests Library
The requests library is likely already a dependency (if not, it’s easy to add). It’s a synchronous HTTP client, easy to use, and reliable. Example usage for a POST:
import requests
response = requests.post(url, headers=headers, json=payload, timeout=30)
response.raise_for_status()  # this will throw for 4xx/5xx codes
data = response.json()
We call raise_for_status() to turn HTTP errors into exceptions, which we catch in our thread. You can also not use it and manually check response.status_code. Either way, after this, parse the JSON for the needed fields. Using requests in a thread means the actual I/O happens in that thread, so it won’t block the GUI. Timeouts: Always set a timeout on requests calls. Without a timeout, a request could hang indefinitely if the network is interrupted. A reasonable default is timeout=15 or 30 seconds for cloud APIs (they usually respond faster than that; OpenAI might take ~5-10s for a large output). For local (LM Studio), you might set a higher timeout like 120s or more, because large models can take longer. requests allows a tuple timeout (connect timeout, read timeout) if needed, but a single value is fine (it applies to both connect and read). Handle requests.exceptions.Timeout specifically to inform the user (“The request timed out, the server may be busy. Please try again or check your network.”). Session Reuse: If you plan to make multiple calls in one run (e.g., for chunking or streaming), consider using a requests.Session to reuse TCP connections. It’s not strictly necessary for a single call, but can improve performance if chunking multiple sequential parts or if the user will do multiple Magic Wand actions. For simplicity, you can create a new session per thread (or have a session per provider cached in a manager). Ensure thread-safety (one session per thread or protect with a lock if shared, but easiest is one session per call).
2.3 Retry Logic with Exponential Backoff
API calls can fail due to transient issues (network blips, rate limits). Implementing a simple retry mechanism improves robustness. For example, if you get a rate limit (429) or 500-series error, you might retry a couple of times after a short delay. Do not retry on 401 (auth error) or 400 (bad request) – those will not succeed without user intervention. Pseudocode:
import time

def make_request_with_retries(url, headers, payload, max_retries=3):
    backoff = 1  # seconds
    for attempt in range(1, max_retries+1):
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=30)
        except requests.exceptions.RequestException as e:
            err = str(e)
            last_exception = err
        else:
            if resp.status_code < 300:
                return resp.json()
            # If we got a response but it's an error status
            err_data = resp.json().get("error") or {}
            code = resp.status_code
            message = err_data.get("message") or resp.text
            # Decide if retryable
            if code in (429, 500, 502, 503, 504):
                last_exception = f"HTTP {code}: {message}"
            else:
                # Non-retryable error (400, 401, 403, etc.)
                raise Exception(f"Request failed: HTTP {code}: {message}")
        # If we reach here, there was an exception or a retryable error
        if attempt < max_retries:
            time.sleep(backoff)
            backoff *= 2  # exponential backoff
    # If we exit loop without return, all retries failed
    raise Exception(f"API request failed after {max_retries} attempts. Error: {last_exception}")
This function attempts up to 3 times, doubling the wait each time (1s, 2s, then 4s). You can tweak backoff parameters. We treat 429 and 5xx errors as retryable. For 429, you might inspect headers: some APIs (like OpenAI) might include Retry-After. If present, sleeping that long is ideal. If not, a fixed backoff as above is fine. Notice we capture the last error message to report if all attempts fail. In your integration, you can wrap the actual call with something like this logic. Be careful not to retry in cases where it might cause duplicate actions the user wouldn’t want. But for Magic Wand, if the first attempt got rate-limited, a second attempt a second later is usually fine (the user just sees a slightly longer wait, rather than an immediate error). If all retries fail, then show the error. Also, limit the total wait – e.g., if using 3 retries, max wait ~1+2+4 = 7 seconds plus initial request time, which is acceptable.
2.4 Real-time Progress Feedback
For potentially long-running operations (especially local or very large cloud requests), provide feedback so the user knows the app is working and not frozen. Several strategies:
Loading Cursor/Spinner: Change the cursor to a wait cursor during processing, or display a spinner animation. CustomTkinter doesn’t have a built-in spinner widget, but you can simulate one (e.g., an indeterminate progress bar or an animated image/gif). Even a simple “Processing…” text with a looping ellipsis (updated via after) can reassure the user.
Progress Bar: If you know the progress, show it. For example, if you implement chunking of the text, you can compute how many chunks and update a progress bar after each chunk (e.g., “Processing chunk 2/5…”). Or if streaming, update progress by characters or tokens received. If not chunking or streaming, you might use an indeterminate bar that just pulses. CustomTkinter has CTkProgressBar which you can put in indeterminate mode by oscillating its value in a loop while busy.
Status Messages: Utilize the status bar or a label to show messages like “Sending request to OpenAI…”, then “OpenAI is processing (this may take a few seconds)…”. If the text is extremely long: “Splitting text into 3 parts due to size… Processing part 1 of 3…”. These can be updated from the background thread via self.after. For example, in the worker thread before making the API call, you could do self.after(0, self.show_action_feedback, "Calling OpenAI API...", "gray") (assuming show_action_feedback is a method to display status text). Then update again when a result comes or if chunking between chunks. Make sure to clear or update the message on completion (e.g., “Magic Wand: Done!”) and on error (“Magic Wand failed: <error>”).
Disable/Enable Controls: As mentioned, disable the Magic Wand button and possibly the text editing area while processing. This prevents the user from editing text or starting another run mid-way, which could complicate things. Re-enable when done or on error.
Implementing these ensures good UX. The user should never be left wondering if the app died. Also handle the scenario of extremely long processing (like local model taking 2 minutes). In such cases, consider periodically updating a message: e.g., after 30 seconds, “Still working, please wait…”
2.5 Cancellation Support
It’s a nice-to-have to let the user cancel a long operation. This is tricky for a single blocking request, but manageable for chunked or streamed processing. Options:
If not chunking/streaming (one big request): We can’t easily kill a requests.post in another thread from the main thread. One approach is to use a shorter timeout and periodically check a flag. A better approach: set a global flag self.cancel_requested = False before starting. Provide a “Cancel” button that sets this flag to True. The thread would need to notice this flag. Without streaming, it’s only going to notice after the request finishes (unless we break the request into smaller parts). So cancellation in this scenario might mean discarding the result if it arrives after user canceled. E.g., the thread checks if self.cancel_requested: return right after the request completes, and you simply don’t apply the changes because user gave up waiting. You should also perhaps cancel on the client side by closing the connection – but requests doesn’t provide an obvious way to abort mid-request from another thread. Another hack: using requests.Session, you could call session.close() from main thread to abort, but that’s not guaranteed to immediately stop the request in progress (it might). This is advanced and not documented, so it’s safer to go with the logical cancellation (ignoring result).
If chunking: This is easier. After each chunk processed, check a cancel_requested flag. If True, break out and stop processing further chunks. You’d then perhaps revert any partial changes or just stop and inform user. (If you hadn’t applied partial output yet, just stop. If you were applying chunk by chunk, you might want to roll back or indicate it was canceled midway.)
If streaming: Also easier – as you read SSE events, check a flag per token or line, and if True, break out of the loop. Also send a signal to actually terminate the request. If using the requests streaming, you can break out of iter_lines(), but the request thread might still be open. In this case, using a requests.Session and calling session.close() or closing the underlying socket could be considered. Alternatively, you can tolerate letting the thread finish but not use the rest of the data.
Provide a Cancel button in the UI only when an operation is in progress. Once clicked, disable it and set the flag. Also update the UI (“Cancelling…”). The worker thread should respect the flag as described. When it stops, re-enable main UI.
Given the complexity, an initial implementation may omit cancel and rely on the user to just wait. But since privacy-focused users might run large local models, cancellation is very useful. Even just stopping after a chunk boundary is fine.
2.6 Thread Safety
When using threads, remember that Tkinter GUI calls must be done on the main thread. We’ve covered using after() for that. Do not directly call or modify widgets from inside the worker thread. For example, do not do self.text_widget.insert("1.0", result) in the background thread – this can cause weird crashes or silent failures. Always funnel it through after. You can pass lambda or partial to after with needed arguments if you want to avoid making a separate method for each callback. For instance: self.after(0, lambda: self.text_widget.insert("1.0", result_text)). CustomTkinter is built on Tkinter so the same rules apply. Also ensure any shared data (like settings or cancel flags) are properly synchronized. In our simple case, a boolean flag and reading settings (which won’t be modified concurrently typically) are fine. If you have something like an output buffer list that the thread and main both access, protect it with a threading.Lock or use thread-safe structures (Python’s list append is atomic for simple objects, but be cautious). Usually, the pattern of computing a result fully in thread, then handing over is safest.
2.7 Asynchronous vs Synchronous Considerations
As mentioned, since we already commit to threads, using Python’s asyncio might be unnecessary. However, for completeness: an alternative design is to run an event loop in another thread and schedule coroutines (especially if you had to manage multiple simultaneous requests or streaming easily). This can complicate a Tkinter app. The simplicity of one thread per operation works well here, given typical usage (maybe one Magic Wand operation at a time). If you anticipate needing to run multiple operations truly in parallel (unlikely – user will likely do one thing at once in the UI), then be mindful of not spawning too many threads. But overall, sticking to sync calls + threads is pragmatic.
2.8 Timeout and Failure Handling in Threads
If a thread times out or encounters an exception, ensure it communicates that back. Our try/except example above does that. You might also consider specific handling like if a streaming generator stops unexpectedly (maybe treat that as an error). Also, guard against unhandled exceptions in threads – if not caught, they will just print to console and the user will have no idea. Always catch broad exceptions in the worker thread and then pass the message back. Possibly log the full stacktrace to a file for debugging while showing a generic error to user. For example, if response.json() fails due to JSON decode error (rare, but can happen if API returns HTML error), catch ValueError and raise a custom exception like Exception("Received invalid response from API"). Then inform the user. Logging can help you improve reliability over time by seeing what errors occur.
2.9 Using AIO (Alternative)
Just to note, some developers might use httpx or aiohttp for async calls. httpx can do synchronous calls too. But since requests is well-tested and likely already used (and synchronous suits our thread model), it’s perfectly fine to use it for all providers: OpenAI, OpenRouter, etc. (For Google’s API, requests is fine; it’s just an HTTPS call. For Anthropic, same; no need for their SDK unless desired). If any provider had long-lived connections, you might lean towards async to avoid thread overhead, but here it’s negligible. Each call will likely complete, thread ends.
2.10 Testing Connections
We will discuss this more in Settings, but in code patterns: have small helper functions to test connectivity to each provider (maybe invoked when the user enters their API key). These should also run in a thread or at least not freeze UI. You might run a quick test call (like list models or a minimal completion) to ensure the key is valid. Implement these tests carefully to not consume too much. For example, for OpenAI, a GET /v1/models with the key is a quick, zero-cost call to verify the key works (it returns model list if authorized)
learn.microsoft.com
. For OpenRouter, as mentioned, GET /api/v1/key is useful to check key and credits
openrouter.ai
. For others, maybe a tiny completion with max_tokens=1 (Claude and Gemini might charge a single token – negligible cost). Use the same threading approach for these tests if triggered from the UI (so the UI doesn’t freeze during the test). And handle success/failure with a message (like “API key verified” or “Key invalid or network issue” in red).
3. Prompt Engineering (Grammar & Writing Correction)
Designing the prompt for the Magic Wand feature is crucial to get high-quality corrections without altering the original meaning or content. We need a prompt that instructs the model to act as a meticulous editor, focusing on grammar and punctuation. Key considerations and strategies:
3.1 Instruction Emphasis
The prompt (especially for OpenAI/Claude) should be provided as a system message (for those APIs that support it). This ensures the model consistently follows the style guidelines. For providers that don’t have a system role (like the basic Google generateText), we embed the instructions at the start of the prompt text. The instructions should cover:
Preserve Meaning: The model should not add new content or omit content. It should output the same sentences and words, just cleaned up. This must be explicit, or the model might paraphrase or shorten things.
Preserve Technical Terms & Proper Nouns: Transcriptions often include domain-specific words, names of people/places, product names, etc. We must tell the model not to “fix” those (e.g., not to correct terminology or change proper noun capitalization except at sentence boundaries). For example: if the transcription says “I used NumPy and scikit learn in my project”, we don’t want the model to expand “NumPy” to “Num Py” or something. The model should assume any odd-looking capitalized word is likely a proper noun or acronym and leave it, unless it’s obviously a case error at the start of a sentence.
Fix Grammar, Spelling, Punctuation: This is the core. It should correct grammatical errors, run-on sentences, fragmented sentences, misuse of tense, etc. It should also add punctuation and capitalization where needed (transcripts often come in all lowercase and with minimal punctuation). We want sentences separated, proper punctuation (periods, commas, question marks), and capitalize proper nouns and sentence beginnings. Also fix obvious spelling mistakes unless they are part of a proper noun (e.g., if someone said a name but it was transcribed phonetically wrong, tricky scenario – but since we don’t have audio, we can’t truly know the correct spelling of names beyond context. The safe route is to leave unique words as-is, assuming they might be names).
Maintain Formatting & Paragraphs: If the transcription text has line breaks or paragraph structure (maybe the user has inserted paragraph breaks manually or there are speaker labels), we should keep them. The instruction should say not to collapse everything into one big paragraph. For example, if each paragraph in the transcription corresponds to a new speaker or a new section, preserve that. The model can still correct within each paragraph, but it shouldn’t merge or split paragraphs arbitrarily. Also, if the transcript uses bullet points or numbered lists (some transcripts might, for example if someone enumerated steps verbally and the user formatted them as a list), the model should maintain the list format. Essentially, “do not reformat the text beyond necessary punctuation/capitalization fixes.”
No Content Changes: Emphasize not to insert words that weren’t spoken, not to remove words except filler if instructed, and not to change the order of information. The output should be the same length (roughly) and content, just cleaner.
Handle Filler Words Carefully: The user specifically noted filler words like “um”, “uh” – typically in transcription cleanup, minor filler words can be removed to improve readability. However, since the requirement says the feature is grammar and writing fix (not content editing), perhaps we err on the side of leaving them (the user can manually remove if they want). The prompt could mention: “Do not remove filler words like ‘um’ or ‘uh’ unless they make the text very hard to read.” This will usually result in them being left in, maybe with a comma or ellipsis after them in text. Or we simply don’t mention them, and likely the model will leave them if we said no content removal. (Experience: GPT might sometimes remove “um” as part of punctuation/grammar fixing because it sees them as disfluencies – to be safe, explicitly saying “retain filler words” could help if user prefers verbatim style). This might be a user preference – some might want filler removed. Possibly a future setting, but for now, include in instructions to keep them.
Tone and Jargon: Ensure the model doesn’t “simplify” technical jargon. For instance, if the transcription is full of medical terms spelled incorrectly, we want them spelled correctly (if we are sure of the correct spelling) but not replaced with layman terms or definitions. So instruct: “Preserve domain-specific vocabulary and correct its spelling only if obviously mis-transcribed.” This is a bit nuanced; the model might not always know if a word was mis-transcribed. But the safe approach: if it recognizes a word and knows correct spelling, fix it; if it’s unsure, probably leave it. The prompt can’t convey that entire logic easily, but we can try. For example: “If a word is unknown or looks like a name or technical term, do not change it.”
Examples (if needed): Sometimes providing a quick example in the prompt helps. For instance: System prompt: “The user will provide a transcribed text. You will output the same text with corrections. For example, if the input is i go school today, output I went to school today.. Do not add extra information.” However, given token constraints, we might skip explicit examples and trust a well-written instruction. If using GPT-3.5 or GPT-4, they usually get “proofread and correct” instructions well.
Here’s a candidate system prompt text incorporating all these: "You are an expert copyeditor. Correct the following transcription for grammar, spelling, punctuation, and capitalization. Preserve the original meaning and all the original content. Do not add or remove any words (other than filler words like 'um' or 'uh' which you should leave as-is unless they severely disrupt readability). Maintain the original formatting and line breaks. Do not alter any technical terms, jargon, or proper nouns – preserve their spelling and casing (unless a term is at the start of a sentence, then capitalize it). Output the corrected transcription only, with no added commentary." This kind of instruction can be given as the system role content for OpenAI/Claude, or prefixed to the text for models that require a single prompt. Note the mention of filler words – we said leave them as-is unless truly problematic. That should signal not to delete them liberally. We also explicitly forbid adding or removing words, which covers that anyway. For Google’s API, since we only have a single prompt.text, we might do:
"Please act as an expert copyeditor and fix grammar, punctuation, and capitalization in the following transcription without changing its meaning or any technical terms. Preserve all original content and formatting.\nTranscript:\n<...text...>"
Including “Transcript:” or similar is a way to clearly delineate instruction vs content in a single prompt string. The model will likely follow that.
3.2 Token and Length Optimization
When dealing with very long inputs (thousands of words), prompts themselves can become large. To optimize:
Keep the instruction concise. The example prompt above is fairly compact given what it achieves. Avoid unnecessary verbiage. Every token counts, especially if we end up chunking and sending the instruction repeatedly.
Use the system role when possible so that you don’t have to prepend the instruction each time to the user content. For OpenAI and Anthropic, the system message is separate and not counted as part of user message tokens (it still counts toward context, but it’s a single copy at top). If we chunk the input into multiple requests, we will have to resend the instructions for each chunk (because each chunk will be a separate API call with its own conversation). That’s fine, but it means if instructions are 50 tokens, and you split into 5 chunks, you spent 250 tokens on repeated instructions. It’s acceptable given the benefit, but something to be aware of.
For local models or others emulating OpenAI, similarly use a system role for the instructions. Many local models follow that format and will behave better with a system prompt guiding them.
For Google’s single-turn API, the instruction and text are combined. We should ensure we don’t unnecessarily repeat phrases. Also consider that Google’s API might not need extremely detailed prompt if the model is tuned for instructions. We might test with a smaller instruction to see if it behaves (e.g., “Fix grammar and punctuation of the following text without changing meaning:” might suffice). But to be safe, a bit more explicitness like we wrote is good.
Chunking Strategy: If the transcription text exceeds model limits (which for some providers could be likely with 10k+ words, especially on GPT-3.5 or local models), we will chunk the text. Key guidelines for chunking:
Chunk at Natural Boundaries: Don’t cut off in the middle of a sentence or word. Ideally, split by paragraph or sentence. A simple approach: split the text by paragraphs (split("\n\n")), then accumulate paragraphs into chunks until the chunk is near the token limit. Or use sentences with nltk or simple .split('. '). We have to be careful because splitting by period might break abbreviations or titles. A more reliable (though heavier) approach is to use a library to detect sentence boundaries, but we might avoid dependencies. A heuristic: find a midpoint and then scan left from that point to find a period or newline to split on. Alternatively, if paragraphs are already present, those are a good unit.
Overlap if Needed: With tasks like summarization, overlapping context can be important. But for proofreading, overlapping chunks can actually cause duplication or unnatural repetition in output. So it’s better not to overlap content when chunking for grammar fixes. Treat each chunk independently but ensure the cut is clean. If a sentence does get cut in half, it’s problematic because one chunk might produce an incomplete correction and the next chunk might not realize it needs to continue a sentence. So do everything possible to split on sentence boundaries.
Maintain Context if There’s Cross-Chunk Dependency: Generally, grammar fixes shouldn’t require context from previous paragraphs. Each sentence can be corrected on its own. However, consistency issues could arise (for instance, if the speaker used a certain phrasing or if some acronym is defined in one paragraph and then used consistently, the model might try to “fix” its casing differently in chunks). There’s a slight risk of inconsistency in punctuation style between chunks (like one chunk might put two spaces after periods, another one space). But that’s minor. As a mitigation, you could enforce a standard formatting in the instructions, or post-process to unify (but that’s likely overkill).
Sequential Processing: Process chunks one by one in order. Only after receiving the corrected output for chunk 1, move to chunk 2, etc. This simplifies memory usage and allows progress updates per chunk.
Joining Output: After all chunks are processed, concatenate them in the original order to form the final corrected transcript. Because we preserved paragraph breaks, joining with a newline should reconstruct the text properly. We must ensure that where we cut, we don’t introduce any double punctuation or missing punctuation. If we cut exactly at a paragraph break or sentence end, it should be fine. Just concatenate with the same delimiter we split (e.g., if we split on "\n\n", then when joining chunk outputs, ensure to put a \n\n between each output chunk as well). The model’s outputs will likely already contain the line breaks that were in the input chunk, so just join chunk outputs directly.
Verification: It might be good to include a quick verification step: count the characters or words of input vs output to ensure nothing got significantly lost or added. They won’t match exactly (because punctuation adds characters, capitalization changes letters, etc.), but word count should be roughly the same. If one chunk’s output is drastically shorter, maybe the model accidentally summarized or dropped something; you might then want to log a warning or inform the user to check that section. But presumably if instructions are followed, it should be fine.
Token Counting: To decide when to chunk, you should know each model’s limits:
GPT-3.5: ~4096 tokens total (prompt + output). If the text might be near that or above, chunk it.
GPT-3.5-16k: ~16384 tokens. Possibly can handle 10k words (~ maybe 15k tokens) in one go, but that’s pushing it. Safer to chunk if we exceed maybe 12k tokens to allow some space for output.
GPT-4: 8192 or 32k depending on variant. If user explicitly chooses GPT-4-32k and they have it, they can handle very large input. But check, because if they think they can but only have GPT-4-8k, the request will fail. So if user picks model with smaller context than text tokens, automatically chunk or warn.
Claude-2: 100k context – likely no chunk needed up to that huge size.
Claude-instant: also 100k. Claude-Opus: 200k. So chunking not needed for typical transcripts.
Google Gemini Pro: 32k. So if text > ~25k words, chunk. Unlikely typical use but possible if transcribing hours of speech.
Local models: likely 4k–8k for many. So chunk at perhaps 3000 tokens (~2500 words) or so if using a 7B or 13B model. Or if user loaded a 32k fine-tuned model (less common), adjust. You might not always know local model context; you could ask the user or infer from model name (e.g., “13B 4K” vs “13B 16K”). Possibly the local /v1/models output contains a context length field if the model YAML in LM Studio has it. If so, you could parse it. If not, safe default is assume 2048 or 4096 for unknown local models and chunk accordingly.
You can implement a simple token counter using OpenAI’s tiktoken for known models. For GPT-3.5/4, use tiktoken.get_encoding("cl100k_base") and encode the text to count tokens. For others, it’s trickier (Claude uses something similar enough, and Google’s we can approximate). Given time, a simpler heuristic: 1 token ~ 4 chars for English. So limit characters to ~ (model_limit * 4) to estimate. For example, for 4k model, ~16k characters (which is around 8-10k words).
Memory Consideration: When chunking in the code, be mindful of memory. Splitting a 100k-character string into, say, 5 chunks of 20k each is fine. But don’t do extremely fine-grained chunks unnecessarily, as each requires an API call overhead. Aim for as few chunks as possible without hitting limits. Quality Check for Chunks: One potential problem is that if a sentence was split, you might get things like a chunk output ending with no period because the sentence wasn’t complete. The next chunk output might start by capitalizing the first word (thinking it’s a sentence start) even though it was actually mid-sentence. To avoid this scenario: try to detect if a chunk ended mid-sentence. For instance, if the chunk ends and the last character is not a sentence-ending punctuation (., ?, !, or maybe quotes/brackets), then it’s likely mid-thought. In such case, you could extend the chunk a bit until a sentence break. Perhaps adjust chunk size a little larger to include the rest of that sentence in this chunk. Or as a simpler fallback: when concatenating, if you see the end of chunk1 output did not end with punctuation but chunk2 output starts as a new sentence, you might insert a missing comma or so. This can get messy; ideally avoid splitting mid-sentence to begin with.
3.3 Prompt Variations for Different Providers
While the general instruction is the same, slight phrasing changes might suit each API’s style:
OpenAI (ChatGPT): It responds well to a direct, clear system prompt as given above. Emphasize “correct the following text” to make it focus. Also telling it its role (“You are an expert copyeditor”) sets the tone. That prompt as system + user message with text will likely yield a perfect correction or near-perfect.
Anthropic (Claude): Claude tends to be very verbose/helpful unless instructed to be concise. It might try to explain changes if not told otherwise. So explicitly say “Output only the corrected text and nothing else.” This prevents it from saying “Sure, here’s the corrected text: ...”. Our instruction above implies that but adding “Output the corrected transcription only, with no extra commentary” helps
learn.microsoft.com
. We saw how Azure’s system message in the example said the assistant is a model, etc. For our prompt, ending with something like “Do not add explanations or comments, just the corrected text.” ensures Claude (and GPT) don’t add apologies or other fluff.
Google: The prompt text should include the instruction followed by the text. Possibly format it clearly, e.g.: "Correct the following transcription for grammar/punctuation (preserve meaning and formatting, don't add or remove content):\n<TRANSCRIPT>" We have to rely on the model to follow that instruction within one prompt. Gemini Pro is quite capable of instruction following (similar to ChatGPT quality). We must ensure to include the actual transcription clearly separated. Using something like Transcript: label as mentioned or quoting the text might help avoid confusion. But since it’s literally the prompt text, it will treat it all as input to act on. Just be cautious not to phrase it as a question – we are commanding it to perform a task. In our example we used an imperative “Correct the following…”. That should be fine.
Local Models: Many local models (if they are fine-tuned on instruction data like Alpaca, Llama-2-chat, etc.) also follow the pattern of a system or an explicit instruction. If using a chat-tuned model, providing the system prompt plus user content should work similarly. If using a raw base model via the /v1/completions endpoint (not likely here, but LM Studio also had a /v1/completions), you might have to prompt in plain text. But we’ll assume a chat or instruct model. So reusing the prompt we have is fine. Possibly local model might be less strict in obeying “don’t add content” – we should watch for that.
Important: All providers should be instructed not to change the formatting. But what if the transcript has some special formatting like timestamps (e.g., “[00:05:30] Speaker A: ...”)? If the text contains timestamps or speaker labels, ideally the model should leave them intact. We might want to mention: “If the text contains timestamps or speaker labels, keep them as is.” However, if a timestamp is not formatted consistently or has minor errors, do we want the model to fix it? Probably not, that’s beyond grammar – we treat timestamps as literal. So add: “Do not modify timestamps or speaker names.” This is niche, but transcripts often have them.
So our refined instruction set (system prompt) might be:
“You are an expert transcription editor. Your job is to fix grammar, punctuation, and capitalization in the user’s transcription text. Preserve the original meaning exactly and do not add or omit any words. Maintain the formatting, including paragraph breaks, timestamps, or speaker labels (do not remove them). Do not alter technical terms, proper names, or jargon – preserve their spelling and capitalization (unless a term is at the start of a sentence, then capitalize it). If filler words like ‘um’ or ‘uh’ are present, leave them in place. Output only the corrected text, with no explanations.”
This is around ~80-90 tokens. It’s a bit long but covers everything. We can trim a bit (maybe the filler word part if we think “no omit any words” covers it, but being explicit is good since sometimes models think removing “um” is not really removing content).
3.4 Ensuring Model Compliance
Even with instructions, sometimes models might slip (especially if the input is very messy or has ambiguous parts). A strategy to minimize risk: few-shot examples. For instance, providing a short example of a before/after might solidify the behavior. But that costs tokens. If chunking, that example repeated each chunk is too expensive. If not chunking, it might be okay. Considering a 10k word input, adding a 2-line example is negligible overhead. For smaller contexts, it might matter. We might skip examples for now because ChatGPT and Claude are quite good at editing given instructions alone. If in testing you find the model sometimes adds a phrase like “Corrected text:” or some apology, you can tweak the prompt (like explicitly saying not to add any introduction). Another point: For truly verbatim transcription correction (some users might want to keep even slang or incorrect grammar if it was intentionally spoken that way, and just fix small typos?), our instructions might over-correct. However, the feature as described sounds like it should produce proper written English (basically making the transcription read like well-written text). That likely means occasionally the model might rephrase minorly to fix grammar (e.g., if the speaker said “He go to store”, corrected would be “He went to the store.” That’s a change of word but a grammar fix, acceptable). We just don’t want it to, say, explain or summarize. Our prompt forbids adding content but allows changing words for correctness. That’s what we want. Finally, after obtaining model output, a good practice is to do a quick sanity check or post-processing:
Remove any trailing punctuation if model oddly adds extra (some models might put an extra period at end – though usually not, they’re pretty clean).
Ensure the output isn’t wrapped in quotes or code fences. E.g., some local models might return the text inside a markdown block or quotes if they are slightly misaligned on instructions. If that happens, strip those out. Our prompt telling “Output only the corrected text” should prevent it, but just be aware.
If the model somehow returns an explanation, you can try to programmatically split it. For example, if output contains two parts like “Corrected text:\nThis is the fixed text…”, you could detect “Corrected text:” and drop everything before it. But ideally the prompt prevents that.
3.5 Prompt for Summarization, Translation, Custom (Future)
While out of scope for the Magic Wand itself, the infrastructure you build can later support summarization, translation, etc. Those would involve different prompts. For summarization, a system prompt like “Summarize the following transcript”. For translation, “Translate the following transcript to Spanish”, etc. It’s good to design the code such that the prompt template is configurable based on task. Perhaps have a dictionary of prompt templates for each “AI task” (GrammarFix, Summarize, Translate, CustomPrompt) that the code fills in with the actual text. For now, implement the GrammarFix prompt as above, but keep in mind extensibility. Maybe store the MagicWand system prompt in settings or a class constant so it can be tweaked without code changes.
4. Settings/Configuration Structure
To accommodate multiple AI providers and user preferences, the application should have a structured settings schema. Since there’s already a SettingsManager handling JSON (likely reading/writing a file), we will extend that JSON to include AI integration details. A suggested JSON schema for settings:
{
  "ai_provider": "openai",            // which provider is currently selected (e.g., "openai", "openrouter", "anthropic", "google", "local")
  "openai_api_key": "",
  "openai_model": "gpt-3.5-turbo",
  "openrouter_api_key": "",
  "openrouter_model": "openai/gpt-4",
  "anthropic_api_key": "",
  "anthropic_model": "claude-2",
  "google_api_key": "",
  "google_model": "models/gemini-1",   // model ID or name; e.g., gemini-1-pro
  "google_use_chat": false,           // maybe a flag if we want to use chat vs text endpoints
  "local_api_url": "http://localhost:1234/v1",
  "local_model": "",                  // e.g., "openai/gpt-oss-20b" or whatever the user’s loaded model id is
  "temperature": 0.0,
  "max_output_tokens": 4096,
  "streaming": false                  // whether to use streaming (if we later add UI for it)
}
This is one way: flat structure. Alternatively, a nested structure per provider could be cleaner:
{
  "provider": "openai",
  "providers": {
    "openai": {
       "api_key": "...",
       "model": "gpt-3.5-turbo"
    },
    "openrouter": {
       "api_key": "...",
       "model": "openai/gpt-4"
    },
    "anthropic": {
       "api_key": "...",
       "model": "claude-2"
    },
    "google": {
       "api_key": "...",
       "model": "models/gemini-1-pro"
    },
    "local": {
       "api_url": "http://localhost:1234/v1",
       "model": "openai/gpt-oss-20b"
    }
  },
  "parameters": {
    "temperature": 0.0,
    "max_tokens": 4096,
    "stream": false
  }
}
Either works. The nested one groups provider-specific keys nicely. The flat one is simpler to access but a bit cluttered. The important part is to store each API key separately, since the user might configure multiple and switch between them. Never expose these keys in logs or error messages (except maybe telling user if invalid). When writing to disk, the JSON file should ideally be in a user-only readable location (on Linux, maybe ~/.config/wisperflow/settings.json with mode 600). On Windows, normal files in AppData are fine but you might mention encryption. Given it’s offline, storing plain API keys in a local JSON file is usually acceptable (privacy-focused users are trusting the app anyway). If you want extra security: you could encrypt the keys using a simple method (though you’d need a local encryption key/password – which then user has to provide or store, which complicates UX). Many apps just store keys plaintext and rely on OS user protections. As a note, ensure the JSON file doesn’t get uploaded anywhere or included in bug reports. Provider Selection UI: In settings dialog, have a dropdown or radio buttons for “AI Provider: OpenAI / OpenRouter / Anthropic / Google / Local”. When the user selects one, show the fields needed for that provider (could dynamically enable/disable fields). For example, if “OpenAI” is selected, show an entry to input OpenAI API key and a dropdown for model (list GPT-3.5, GPT-4, etc). If “Local” is selected, show an entry for “Local API URL” (default to http://localhost:1234/v1) and perhaps a field for “Model ID” or even a “Refresh models” button that calls GET /v1/models to list what’s loaded (assuming LM Studio is running to respond). For “Google”, show an input for API key and maybe a dropdown for model (though likely only Gemini models are available; you might just have “Gemini Pro” and “Gemini Ultra” as choices which map to certain model IDs internally). Or allow free-form model ID in case Google adds more (like “text-bison-001” or future versions). For “Anthropic”, show API key and model choices (Claude 1, Claude 2, Claude-instant, maybe Claude 3 if user has it). Possibly list: claude-2, claude-instant-1.2, claude-2.1, etc. For “OpenRouter”, API key and then maybe allow choosing a model from a list of popular ones (like GPT-4, GPT-3.5, Claude via OpenRouter, etc.). Because OpenRouter key can access many, you might provide a drop-down of a few known model strings (they have a huge list though). Perhaps just have a text field or a limited set: “OpenAI GPT-4”, “OpenAI GPT-3.5”, “Anthropic Claude-2”, etc., that fill the model field accordingly (with correct prefix). For flexibility, maybe allow free text as well with validation on use (if it errors out, user will know it might be wrong). Storing Temperature & Max Tokens: These parameters might apply globally or per provider. Simpler is global (since they serve similar purpose for all). Temperature we’ll keep default 0 for Magic Wand (we want deterministic output). But exposing it in settings is okay for advanced users – maybe someone wants a bit of creativity even in corrections (though that’s unusual). For summarization or custom prompts, they might adjust temperature. So having it in settings helps future features. Max tokens can also be global; you might adjust it internally per model (like if user sets 2048 but model is GPT-3.5-16k, you could still allow up to 4096 etc if needed). But using the user’s preference is fine. For Magic Wand specifically, max_tokens should be roughly the length of input (to allow rewriting entire text). A safe default is something like 90% of model context minus instruction tokens, so that output plus input fits. But for simplicity, maybe default max_tokens = 1024 or 2048. If the transcription is longer and chunking, we’ll manage anyway. Possibly each chunk we feed will be at most e.g. 3000 tokens input, then setting max_output_tokens to say 3000 as well to ensure it can output entire chunk corrected. We could dynamically adjust max_tokens per chunk = len(chunk_tokens) + 50 or something for punctuation overhead. That might be better than a fixed setting, frankly. But having a cap in settings is still good to avoid runaway outputs if a model goes off track. Secure Storage of API Keys: As noted, storing in JSON is okay if file is protected. If more security is needed: using the OS keyring or vault (Keychain on Mac, Credential Manager on Windows, etc.). That adds complexity and user might need to re-enter keys if those expire. Given offline context, likely fine to store directly. Perhaps add a note in documentation that keys are stored locally in a config file. The user base being privacy-focused might trust that, or they’ll use the local option anyway. Validating API Keys in Settings UI: When the user enters a key and selects a provider, you can have a “Test Connection” button. Implement it to attempt a minimal call:
OpenAI: call GET https://api.openai.com/v1/models with the key
learn.microsoft.com
. If status 200, success (maybe parse and ensure that the desired model is in the list or that any call works). If 401, key invalid. If 403 or others, show error (maybe they need to set up billing if quota issues, but that’s rare on a test listing call – listing might be allowed even if out of quota).
OpenRouter: call GET https://openrouter.ai/api/v1/key with auth
openrouter.ai
. On 200, you get back JSON with credit info – good, key works. If 401/403, invalid.
Anthropic: no quick GET, so perhaps do a test chat with the smallest possible completion: e.g., send a prompt: user: “Hello.” with max_tokens=1. Or use their /v1/models if exists. The docs mention an Admin API for listing models, but not sure if the regular key can list. Possibly not publicly. So a small completion might be the way. If the key is invalid, you’ll get 401 quickly anyway. If valid, you’ll get a short response. We can throw it away or display success.
Google: GET https://generativelanguage.googleapis.com/v1beta2/models?key=API_KEY as noted
ai.google.dev
. If key is valid and project enabled, you get a list of models accessible. If the user hasn’t enabled the API or key is wrong, you get an error (likely 403 with message). That is a good test. Alternatively, use the countTextTokens method with a small string to verify key and that the model is accessible, but listing models is simpler and free.
Local: Attempt GET http://localhost:1234/v1/models. If the local server is up and running, you get a response (list of models). If connection refused, then LM Studio isn’t running or port different. If 404, maybe wrong path. For local, the “Test” button could also attempt to call a small completion if models list is empty (like if no model loaded, GET might return an empty list or some message). But even an empty list means connection is working at least. You can interpret: if no models, prompt user to load one in LM Studio.
Implement these tests with threading as well, or at least ensure the UI doesn’t freeze (the calls are small, but network latency could still freeze for a second or two, which is noticeable). Perhaps run test on a separate thread and update a label “Testing...” and then result. Temperature & Max Tokens in UI: Provide a slider for temperature (0 to 1 or 2). 0 default, maybe allow up to say 1.0 for creativity in future features. Max tokens – maybe a slider or numeric up/down. But since context varies by model, you might just let user enter a number or choose relative (“Short”, “Medium”, “Long” output). For Magic Wand, max tokens should be roughly equal to input length. Possibly you hide max_tokens from UI for Magic Wand because ideally the output should be same size as input – you might just internally set it equal to input length + 10% or something. But for consistency of infrastructure, having it configurable is okay. Perhaps default to 1000 or 2048, which covers most moderate texts. If input is longer, you either chunk or if not chunking, maybe override temporarily. Storing and Reading Settings: The JSON structure should be documented in code, so any change is handled in version updates. For example, if the user updates the app and new fields are introduced (like adding Google settings), handle default values for old configs. The SettingsManager likely has methods to get with default if not present. Ensure when writing back, you don’t lose any new fields. Also, you might want to mask API keys in the UI (show “****” or similar) to avoid shoulder-surfing issues. But allow toggling to view in case they need to verify. CustomTkinter doesn’t have a masked entry by default, but a normal Entry with show="*" can mask input. Provide a “Show Key” checkbox to toggle the mask. Finally, be sure to validate user input in settings fields:
API keys: Check length/format if possible (OpenAI keys start with sk- and are ~51 chars). If the user pastes something that doesn’t match the expected pattern, warn them early (but don’t entirely forbid because patterns can change). At least trim whitespace.
URL for local: ensure it starts with http:// or https:// and ends with /v1 perhaps. If user leaves off /v1, we can add it or prompt.
Model names: If user enters a model name not recognized (like a typo), they’ll get an error only when using it. Could proactively validate if possible (e.g., if OpenAI model not one of known list, warn, but also allow if OpenAI adds new models or user uses a fine-tuned model name).
Temperature: numeric between 0 and 2 (OpenAI allows 0–2). Clip it.
Max tokens: integer >0. Also possibly cap by maybe 32768, since no model beyond that currently.
5. Error Handling & User Experience
A robust user experience involves not just executing the feature, but gracefully handling all the things that can go wrong. We’ve touched on many errors in context above; here we summarize common scenarios and how to present them to the user: 5.1 Invalid or Missing API Key: If the user tries to run Magic Wand and the selected provider requires an API key that isn’t set (or is clearly invalid format), stop immediately and prompt them. For example: “OpenAI API key is not set. Please go to Settings and enter your API key.” If a key is set but the API returns an auth error (401/403), catch that and show: “Authentication failed – your OpenAI API key may be invalid or not authorized.”
reddit.com
 In the error message, avoid printing the key or full response raw. Instead, use a friendly interpretation. For example, OpenAI’s error JSON on invalid key looks like: {"message": "Incorrect API key provided", "code": "invalid_api_key"}
reddit.com
. You can map that to a user message: “Incorrect API key. Please double-check your OpenAI key.” For other providers, similarly:
OpenRouter: 401 likely means wrong key. Message: “OpenRouter API key invalid.”
Anthropic: 401/403 – “Anthropic API key invalid or not authorized. (Ensure your key has API access enabled.)”
Google: 403 with message about API key not valid
postman.com
 – “Google API key invalid or project not enabled for Generative Language API.”
Local: not applicable to key, but if we treat api_key field empty for local (no key needed), that’s fine.
5.2 Rate Limit Exceeded: If a rate limit is hit (429 status), inform the user that the service is busy or limit reached. For OpenAI, message might say "Rate limit reached" or "Too Many Requests". You can say: “OpenAI rate limit exceeded. Please wait and try again in a moment or reduce the frequency of requests.” For OpenRouter, if using free models heavily, they might hit daily cap – the error might be 429 or 402 with message about credits
openrouter.ai
. If 402, say “OpenRouter credit exhausted. Please top-up credits on OpenRouter’s dashboard or use a different model/key.” For Anthropic, if 429, likely just say “Anthropic API rate limit reached, please slow down.” Possibly suggest upgrading if applicable. Google’s case: they might rarely hit 429 if free quota of 60/min is exceeded. If that happens, say “Google API quota exceeded, please wait a minute.” 5.3 Network Timeouts/Errors: If the HTTP request fails due to network (e.g., no internet for cloud providers), requests will raise an exception. Catch it and show: “Network error: Unable to reach <Provider> API. Please check your internet connection.” Possibly include e.strerror or a simplified message from exception. If it’s a DNS issue or SSL error, messages can be technical; best to just say “Network connection failed.” If the request times out (after our timeout), catch requests.Timeout and say: “The request to <Provider> timed out. The server may be busy or your connection is slow.” For local, if network error occurs, it’s likely “Connection refused” if LM Studio not running. In that case, specifically: “Cannot connect to LM Studio at the specified URL. Make sure LM Studio is running and the API server is enabled (check the port).” We can detect connection refused vs other errors via the exception type (ConnectionError). 5.4 Model Not Available / Invalid Model: If the API returns an error that the model doesn’t exist or user doesn’t have access (OpenAI’s model_not_found or similar)
community.openai.com
, show: “The selected model ‘XYZ’ is not available. You may not have access to this model, or the name may be incorrect.” And then fallback suggestion: “Please check your settings and select a valid model.” Similarly for other providers:
OpenRouter: if a model name is wrong, it might just pass through to underlying and error. If using an invalid combination, OpenRouter might return a message like “invalid model”. Handle like above.
Anthropic: If user put “claude-3” but key only has Claude 2 access, error might be 404 with message. Show: “Anthropic model not available: you might not have access to that version.”
Google: If model ID is wrong or Ultra not accessible, response error status might be NOT_FOUND or PERMISSION_DENIED. Show: “Gemini model not available or not enabled for your account.”
Local: If user enters a model name that’s not loaded, LM Studio often returns a message "The model 'name' does not exist or is not loaded." You could catch that from the error or the 400 response and inform: “Local model not loaded. Please load the model in LM Studio or update the model name in settings.” Perhaps even guide: "Tip: Use the LM Studio app to load the desired model, then update the model identifier in settings."
5.5 Insufficient Credits / Payment Issues:
OpenAI: if user’s account has run out of credit or free trial expired, OpenAI sometimes gives a specific error (402 or 429 with message about billing). If we catch an error message like “You exceeded your current quota”
community.openai.com
 or “insufficient_quota”, show: “OpenAI API quota exceeded – check your plan and billing.” This is similar to rate limit but usually means monthly hard limit or no payment.
OpenRouter: 402 means negative credit
openrouter.ai
. “OpenRouter credits exhausted – please add credits on OpenRouter.”
Anthropic: if they had a credit system, not sure if they do. Possibly keys have usage limits. If so, error might be 402 or 429 with message. Just interpret accordingly if we see something like “credit”.
Google: If free quota exhausted (daily), error might come as 429 or a Google-specific error code. Message: “Google API daily quota exhausted. You may need to enable billing in Google Cloud if you need more usage.”
5.6 Malformed/Unexpected Response: If response.json() fails, it likely means the response wasn’t JSON (maybe an HTML error or a Cloudflare block or something). In such case, we can treat it as an error: “Received an unexpected response from the API.” Possibly instruct user to check their network or try again. This is rare if we handle HTTP errors, but could happen if something proxies the request or if an error page is returned. For local, if LM Studio crashed and returned some stack trace text, similar handling. 5.7 Partial Output / Incomplete Correction: If for some reason the output doesn’t cover the whole text (like the model stopped mid-way with finish_reason = length), then the user will see an incomplete transcription. We should try to detect that. E.g., if output text is significantly shorter than input or if the last character isn’t an appropriate ending (no punctuation where expected), we might warn: “Warning: The output may be incomplete (the AI may have hit a limit).” And perhaps offer to run remaining text. But an automated way: if we chunk, we avoid this by design. If we didn’t chunk and it got cut off, that’s on us for mis-setting max_tokens. Ideally set max_tokens high enough. If it still happens (maybe the model early stopped), you can either automatically re-invoke the API with the remaining part or just warn. For first version, a simple approach: if len(output) < 0.5*len(input) (and input length > some threshold), suspect truncation. But careful: if user’s text was mostly errors and model “fixed” by condensing ironically, that violates instructions but could happen if model decided to shorten (shouldn’t if instructed well). 5.8 GUI Feedback Mechanisms:
Dialogs vs Status Bar: For major errors (like no API key, or configuration needed), you might pop up a message box (CTkMessagebox or even tk messagebox) to ensure the user sees it. For recoverable minor things (like a slight retry, or progress), a status label or console log might suffice. Because privacy users likely prefer minimal disturbance, use pop-ups only for critical issues or things requiring user action. E.g., “No API key” definitely needs attention – a dialog guiding them to settings is good. A rate limit error could be just shown in a status label in red: “Error: Rate limit hit, try again later.” That might be enough. If multiple errors can occur, you could use the show_action_feedback method (which likely shows a status message in the UI with a color). Use red color for errors. Possibly also log details to a debug log file if the user needs to report problems.
Consistency: Use user-friendly language, not raw API jargon. E.g., say “API key” rather than “Bearer token”. “Service” or “AI provider” rather than “endpoint”. Essentially, surface what they need to do (like “please check your API key / account”).
During processing: As previously mentioned, disable editing. If you allow undo, store the original text first in memory so you can restore if needed. Actually, implementing undo might be as easy as calling self.text_widget.edit_undo() if the insertion of new text is done through the widget’s undoable methods. Tkinter text widget supports an undo stack if configured. Alternatively, simpler: just save the original text to a variable before replacing, and if user hits undo (your custom undo for Magic Wand), you set the text back. We cover more in UI/UX below.
5.9 Fallback Strategies:
If one provider fails and the user has others configured, you might consider automatically trying another. However, this could be risky: maybe the user only wants local and not to send data to cloud. Or maybe OpenAI failed but OpenRouter (which may use OpenAI behind scenes) might still succeed. It’s probably better not to automatically switch providers without user consent, as that might violate their expectation (especially sending data to a cloud when they thought it would stay local). Instead, just show error and let user decide to switch provider and retry. The only “fallback” that is safe automatically is maybe if a particular model is too large input and fails, you could fall back to splitting or to another model with bigger context (if available to the same provider). For example, if user picked GPT-3.5 and input is 10k tokens (and you didn’t chunk for some reason), the request will error. You could catch that and say “Input too large for GPT-3.5. Switching to GPT-3.5-16k model...” if the user has access to it. But that assumption is tricky and might not hold (and requiring them to have that model). So better approach: proactively chunk or warn to choose a model with larger context. In settings, you could even show next to model dropdown the context size info to educate user. For local, if a huge text fails (no error maybe, but the model might output gibberish if context overflow), fallback could be to automatically chunk for local even if not needed for others. In implementation, likely chunking will be triggered by known context size. You might allow configuration: e.g., an advanced setting “Force chunking for local models with context [value]” where value default 2048 or something. But you can also attempt to detect context in local by sending a very long prompt and see if it truncates. This is too hacky. Simpler: assume local small context, and chunk by default if >4000 tokens for local. 5.10 Logging and Debugging: Provide verbose logs (maybe to console or a log file) when --debug mode or such is enabled. This can help you support issues. But by default, don’t spam logs with sensitive data (like whole text or keys). Possibly log just event like “OpenAI API returned 429 at 10:00pm, will retry” etc. If user reports an issue, such logs can help identify, say, a partial response or something. But ensure logs are stored locally only.
6. Code Examples
Below are code snippets illustrating key parts of the implementation. These are simplified for clarity and should be adapted into the application’s structure (e.g., methods inside a class, handling of self, etc.). 6.1 Making a request to each provider – here we show how to call the API for each supported provider in Python using requests.
OpenAI API Call Example:
import requests

def call_openai_api(text: str, api_key: str, model: str = "gpt-3.5-turbo", temperature: float = 0.0, max_tokens: int = None) -> str:
    # Prepare the prompt messages
    system_msg = {
        "role": "system",
        "content": "You are an expert transcription editor. Fix grammar, punctuation, and capitalization without changing the meaning or any words."
    }
    user_msg = {
        "role": "user",
        "content": text
    }
    messages = [system_msg, user_msg]
    # Determine max_tokens: if not provided, set a default based on input length
    token_limit = 4096  # default for gpt-3.5
    if model.endswith("16k"):
        token_limit = 16384
    elif model.startswith("gpt-4-32k") or model.endswith("-32k"):
        token_limit = 32768
    # If max_tokens not specified, set it to roughly input length + 10%
    # (For safety, ensure it's not above model limit)
    if max_tokens is None:
        # Approximate tokens in input (4 chars per token heuristic)
        approx_tokens_in = max(1, len(text) // 4)
        max_tokens = min(token_limit - approx_tokens_in, 2048)
    # Create request payload
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    # Set headers
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    resp = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=30)
    if resp.status_code != 200:
        # Handle error (raise exception with message)
        error_info = resp.json().get("error", {})
        err_msg = error_info.get("message", resp.text)
        raise Exception(f"OpenAI API error {resp.status_code}: {err_msg}")
    data = resp.json()
    result = data["choices"][0]["message"]["content"]
    return result
This function takes the input text and an API key (plus model and params) and returns the corrected text. We set up the messages array with a system prompt (a concise instruction) and the user content. We dynamically decide max_tokens if not provided, based on input length and model context. We then do a POST request. We check for non-200 status and raise an Exception with the error message
learn.microsoft.com
. On success, we parse the JSON and extract the assistant content
learn.microsoft.com
. Note that if streaming were desired, we would handle resp.iter_lines() here instead.
Anthropic API Call Example:
def call_claude_api(text: str, api_key: str, model: str = "claude-2", temperature: float = 0.0, max_tokens: int = None) -> str:
    # Prepare messages for Claude
    system_msg = {
        "role": "system",
        "content": "You are a transcription assistant. Correct grammar and punctuation without changing meaning or content."
    }
    user_msg = {"role": "user", "content": text}
    messages = [system_msg, user_msg]
    # Default max_tokens if not set
    # Claude models have large context; we'll default to len(text)*1.1 tokens, capped at maybe 100k
    if max_tokens is None:
        approx_tokens_in = max(1, len(text) // 4)
        max_tokens = int(approx_tokens_in * 1.1) + 50
        max_tokens = min(max_tokens, 100000)  # Claude 2 supports up to 100k output (theoretically)
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "Content-Type": "application/json"
    }
    resp = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload, timeout=60)
    if resp.status_code != 200:
        err = resp.text
        try:
            err_data = resp.json()
            # Anthropic error might not always have nice JSON error, but try
            if "error" in err_data:
                err = err_data["error"]
            elif "message" in err_data:
                err = err_data["message"]
        except ValueError:
            pass
        raise Exception(f"Anthropic API error {resp.status_code}: {err}")
    data = resp.json()
    # Claude returns content as list of segments
    segments = data.get("content", [])
    result = "".join(seg.get("text", "") for seg in segments)
    return result
This function is similar but for Claude. We set the system and user messages. We compute a default max_tokens allowing a bit more than input length (since Claude can handle a lot, giving it more doesn’t harm except maybe cost) – we cap at 100k to avoid insane values. We include the required headers (x-api-key and anthropic-version)
docs.claude.com
. Timeout set to 60s as large outputs can take longer. We handle errors: attempt to parse JSON for error (Anthropic might give JSON errors or maybe not). Then parse the content list from the response
docs.claude.com
 and stitch together all “text” parts. This yields the corrected text.
Google Gemini API Call Example:
def call_gemini_api(text: str, api_key: str, model: str = "models/gemini-1", temperature: float = 0.0, max_output_tokens: int = None) -> str:
    # Compose prompt with instruction and text
    prompt_text = ("Correct the following transcription for grammar, punctuation, and capitalization, "
                   "without changing the meaning or any names/technical terms:\n" + text)
    if max_output_tokens is None:
        approx_tokens_in = max(1, len(text)//4)
        max_output_tokens = int(approx_tokens_in * 1.2) + 50  # allow some growth
        max_output_tokens = min(max_output_tokens, 10240)  # 10k cap by default
    payload = {
        "prompt": { "text": prompt_text },
        "temperature": temperature,
        "candidateCount": 1,
        "maxOutputTokens": max_output_tokens
    }
    url = f"https://generativelanguage.googleapis.com/v1beta2/{model}:generateText?key={api_key}"
    resp = requests.post(url, json=payload, timeout=30)
    if resp.status_code != 200:
        try:
            err_data = resp.json()
            err_msg = err_data.get("error", {}).get("message", resp.text)
        except ValueError:
            err_msg = resp.text
        raise Exception(f"Google Gemini API error {resp.status_code}: {err_msg}")
    data = resp.json()
    candidates = data.get("candidates")
    if not candidates:
        # Possibly filtered or empty output
        raise Exception("Gemini API returned no result (output may have been filtered).")
    result = candidates[0].get("output", "")
    return result
This function calls Google’s API (v1beta2). We build a single prompt.text combining instructions and the text. (We instruct similarly to other prompts.) We estimate maxOutputTokens – note Google’s models might have a lower default limit if not specified, so we set it. We cap at 10240 which is roughly 4x of 2.5k-word input, should suffice for corrections. (If text is bigger, ideally we chunk anyway.) We then POST to the appropriate URL with the API key in query param
ai.google.dev
. We parse the result: the JSON has candidates, we take the first candidate’s output
ai.google.dev
. If candidates is empty, it likely means content was filtered due to policy (the API might return an empty array if it refused to generate). In that case, we raise an exception indicating it (so we can show user that the content might have been blocked). We could also handle safetyFeedback here if needed (to give user specific info on what was blocked), but for now a generic message is fine.
OpenRouter API Call Example:
def call_openrouter_api(text: str, api_key: str, model: str = "openai/gpt-3.5-turbo", temperature: float = 0.0, max_tokens: int = None) -> str:
    # Use same system-user prompt approach as OpenAI
    messages = [
        {"role": "system", "content": "You are an expert editor. Fix grammar/punctuation without altering meaning."},
        {"role": "user", "content": text}
    ]
    # If no max_tokens specified, we can omit it and let OpenRouter default or use model's default
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    resp = requests.post("https://openrouter.ai/api/v1/chat/completions", headers=headers, json=payload, timeout=30)
    if resp.status_code != 200:
        err = resp.text
        try:
            err_data = resp.json()
            err_msg = err_data.get("detail") or err_data.get("error") or err_data
            err = err_msg
        except ValueError:
            pass
        raise Exception(f"OpenRouter API error {resp.status_code}: {err}")
    data = resp.json()
    # Extract content similar to OpenAI
    choices = data.get("choices")
    if not choices:
        raise Exception("OpenRouter returned no choices.")
    result = choices[0]["message"]["content"]
    return result
This looks much like the OpenAI call, because OpenRouter’s API is compatible
openrouter.ai
. We send the messages with the provided model (which might be an OpenAI or Anthropic model reference under the hood). We handle errors – OpenRouter might return errors with a different structure (sometimes {"detail": "error message"} or similar), so we try to parse and extract any message. On success, we parse out choices[0].message.content like OpenAI
openrouter.ai
.
LM Studio (Local) API Call Example:
def call_local_api(text: str, base_url: str = "http://localhost:1234/v1", model: str = "", temperature: float = 0.0, max_tokens: int = None) -> str:
    # If model ID is required, ensure it's provided
    if not model:
        raise Exception("No local model specified.")
    # Use the OpenAI-format payload
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant that corrects text."},
            {"role": "user", "content": text}
        ],
        "temperature": temperature
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens
    url = f"{base_url}/chat/completions"
    try:
        resp = requests.post(url, json=payload, timeout=120)
    except requests.exceptions.ConnectionError:
        raise Exception("Cannot connect to local AI server. Is LM Studio running?")
    if resp.status_code != 200:
        # LM Studio might return OpenAI-like error object
        err_msg = resp.text
        try:
            err_data = resp.json()
            if "error" in err_data:
                # error might be a dict with message
                if isinstance(err_data["error"], dict):
                    err_msg = err_data["error"].get("message", err_msg)
                else:
                    err_msg = str(err_data["error"])
        except ValueError:
            pass
        raise Exception(f"Local API error {resp.status_code}: {err_msg}")
    data = resp.json()
    choices = data.get("choices")
    if not choices:
        raise Exception("Local API returned no choices.")
    result = choices[0]["message"]["content"]
    return result
This function calls the local LM Studio API. We build the payload just like OpenAI. We make a POST to http://localhost:1234/v1/chat/completions (or the configured URL)
lmstudio.ai
. We catch ConnectionError specifically to give a friendly message about LM Studio not running. We then handle errors: LM Studio’s errors might come as a JSON with an "error" field. In OpenAI style, this could be {"error": {"message": "...", "type": ...}}. We attempt to parse that and extract message. If not JSON, use resp.text. On success, it’s the same format as OpenAI’s response, so we parse out choices[0].message.content
learn.microsoft.com
. We set a longer timeout (120s) because local inference can be slow. 6.2 Example: Handling Streaming Response (for OpenAI, similarly for others). If we want to stream partial corrections to the UI, here’s how one might implement reading the stream:
def stream_openai_correction(text: str, api_key: str, model: str, on_token_callback):
    import json
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "Fix grammar and punctuation."},
            {"role": "user", "content": text}
        ],
        "temperature": 0,
        "stream": True
    }
    with requests.post(url, headers=headers, json=payload, stream=True) as resp:
        if resp.status_code != 200:
            # handle error similarly as before
            raise Exception(f"Stream request failed: {resp.status_code}")
        partial_text = ""
        for line in resp.iter_lines():
            if line:
                # OpenAI streams lines beginning with 'data: '
                decoded_line = line.decode("utf-8")
                if decoded_line.strip() == "data: [DONE]":
                    break
                if decoded_line.startswith("data:"):
                    data = json.loads(decoded_line[len("data:"):])
                    # Each chunk has 'choices' with 'delta'
                    delta = data["choices"][0].get("delta", {})
                    content_part = delta.get("content")
                    if content_part:
                        partial_text += content_part
                        on_token_callback(content_part)  # send the new part to UI
        return partial_text  # final full text
This function opens a streaming request (stream=True) and iterates over the server-sent events
postman.com
. We parse each data line, ignoring the “[DONE]” sentinel. On receiving a delta with content, we append it to partial_text and invoke a callback (which could update the text widget in the main thread). This approach requires that on_token_callback uses something like app.after to put text into the widget, since this function runs in a background thread. For example, on_token_callback could be something that does self.after(0, self.text_widget.insert, "end", content_part) to append new text live. After loop, we return the full text (though we might not even need it if the UI already has it fully). Similar logic applies for other providers’ streaming (OpenRouter’s stream=true works the same, LM Studio’s SSE has different fields but similar concept). 6.3 Example: Chunking a long text – splitting into manageable segments and processing sequentially:
def chunk_text(text: str, max_chars: int) -> list:
    # Split text into chunks not exceeding max_chars, at sentence/para boundaries
    chunks = []
    current = ""
    for paragraph in text.split("\n\n"):  # split by blank line paragraphs
        if not paragraph:
            continue
        paragraph_with_break = paragraph + "\n\n"
        if len(paragraph_with_break) > max_chars:
            # If a single paragraph is too big, then split by sentences
            sentences = re.split(r'(?<=[.!?]) +', paragraph)
            for sent in sentences:
                if not sent:
                    continue
                sent = sent.strip()
                # If even a single sentence is huge (rare), just force split
                while len(sent) > max_chars:
                    current = sent[:max_chars]
                    chunks.append(current)
                    sent = sent[max_chars:]
                # Now sent is <= max_chars
                if len(sent) + len(current) + 1 > max_chars:
                    # current chunk is full, start new
                    if current:
                        chunks.append(current)
                    current = sent
                else:
                    # accumulate sentence in current chunk
                    current = (current + " " + sent).strip()
                # If current chunk reached near max size, flush it
                if len(current) >= max_chars:
                    chunks.append(current)
                    current = ""
            # After processing this paragraph, continue to next
            continue
        # If adding this paragraph to current chunk exceeds limit, flush current
        if len(current) + len(paragraph_with_break) > max_chars:
            if current:
                chunks.append(current.strip())
            current = paragraph_with_break
        else:
            # Append paragraph to current chunk
            current += paragraph_with_break
    # Append any remaining content
    if current:
        chunks.append(current.strip())
    return chunks

def magic_wand_with_chunking(text: str, provider_call_func) -> str:
    # Determine chunk size in characters based on provider context (e.g., ~ 15000 chars for 4096 tokens)
    max_chars = 15000  
    segments = chunk_text(text, max_chars)
    corrected_segments = []
    for i, seg in enumerate(segments, 1):
        # Optionally update UI status: e.g., "Processing part i/N..."
        corrected = provider_call_func(seg)
        corrected_segments.append(corrected)
    # Join the corrected segments
    result_text = "".join(corrected_segments)
    return result_text
This code first defines chunk_text to split by paragraph, and further by sentences if needed, not to exceed max_chars per chunk. It uses a regex to split sentences by punctuation boundaries. (This is a heuristic: it splits on . , ! , ? followed by space). It accumulates sentences into chunks ensuring chunk length <= max_chars. max_chars should be chosen based on provider token limit minus some buffer for instructions. For example, if model context ~4096 tokens (~16k chars), using 15000 chars as chunk target is a bit below that. You might adjust for different providers (for Claude maybe 100k, but you might not chunk for Claude at all). The magic_wand_with_chunking function then splits the text and iteratively calls a provider_call_func on each chunk (this would be one of the earlier API call functions, already handling API keys etc, possibly partially applied or as a lambda capturing those params). It collects corrected chunks and joins them. We join with no separator because chunk_text ensures original newlines are preserved in each chunk end/start appropriately. (One risk: if we split at a paragraph boundary, we might end up with no extra newline between chunk outputs. But our chunk function adds "\n\n" after each paragraph except last in chunk, and strips trailing from chunk, so when concatenating, the break between chunks might lose one newline. We might need to ensure we preserve exactly one \n\n between two chunk pieces. An easy fix: join with "\n\n" as separator between segments. But that might add an extra blank line if one already present. To be safe, perhaps store the separation in chunk output explicitly. This can be refined.) This chunk approach prioritizes not splitting sentences. If a sentence was split due to extreme length, it just chunks it as is. That’s okay. 6.4 Example: Async API call from Tkinter (Thread usage) – shown partially earlier, but here as a small snippet integrating with UI:
# Inside the Application class:

def on_magic_wand_button_click(self):
    # Called when user clicks the "Magic Wand" button
    if self.settings["ai_provider"] in ("openai", "openrouter", "anthropic", "google") and not self.api_key_available():
        self.show_action_feedback("No API key for selected provider. Please configure in Settings.", color="red")
        return
    text = self.transcript_text_widget.get("1.0", "end-1c")
    if not text.strip():
        return  # nothing to do
    # Disable button and save original text for undo
    self.magic_button.configure(state="disabled")
    self.original_text_backup = text
    provider = self.settings["ai_provider"]
    threading.Thread(target=self._magic_wand_thread, args=(provider, text), daemon=True).start()
    self.show_action_feedback("Magic Wand is processing...", color="blue")

def _magic_wand_thread(self, provider, text):
    try:
        if provider == "openai":
            result = call_openai_api(text, self.settings["openai_api_key"], self.settings["openai_model"], 
                                      temperature=self.settings.get("temperature", 0.0))
        elif provider == "openrouter":
            result = call_openrouter_api(text, self.settings["openrouter_api_key"], self.settings["openrouter_model"], 
                                         temperature=self.settings.get("temperature", 0.0))
        elif provider == "anthropic":
            result = call_claude_api(text, self.settings["anthropic_api_key"], self.settings["anthropic_model"], 
                                      temperature=self.settings.get("temperature", 0.0))
        elif provider == "google":
            result = call_gemini_api(text, self.settings["google_api_key"], self.settings["google_model"], 
                                      temperature=self.settings.get("temperature", 0.0))
        elif provider == "local":
            result = call_local_api(text, self.settings["local_api_url"], self.settings["local_model"], 
                                     temperature=self.settings.get("temperature", 0.0))
        else:
            raise Exception("Unknown AI provider.")
    except Exception as e:
        err_msg = str(e)
        # Schedule error handling in UI thread
        self.after(0, self._magic_wand_failed, err_msg)
        return
    # On success, schedule UI update
    self.after(0, self._magic_wand_complete, result)

def _magic_wand_complete(self, corrected_text):
    # Replace text in widget with corrected_text
    self.transcript_text_widget.delete("1.0", "end")
    self.transcript_text_widget.insert("1.0", corrected_text)
    self.show_action_feedback("Magic Wand: Correction complete.", color="green")
    self.magic_button.configure(state="normal")
    # Optionally, enable an "Undo Correction" button if needed.

def _magic_wand_failed(self, error_message):
    self.show_action_feedback(f"Magic Wand failed: {error_message}", color="red")
    self.magic_button.configure(state="normal")
This shows the flow: when button clicked, we validate key and input. We disable the button and spawn the thread _magic_wand_thread. We give feedback "processing..." in blue. In the thread, based on provider, we call the appropriate function. (We pass text and needed keys from settings.) We catch exceptions and use self.after to call _magic_wand_failed or _magic_wand_complete. In the UI thread callbacks, we update the text widget and re-enable the button, showing either success (green message) or failure (red). We also stored original_text_backup for potential undo. Implementing undo could be as simple as:
def undo_magic_wand(self):
    if hasattr(self, "original_text_backup"):
        self.transcript_text_widget.delete("1.0", "end")
        self.transcript_text_widget.insert("1.0", self.original_text_backup)
        self.show_action_feedback("Reverted to original transcription.", color="yellow")
And have an "Undo" button that calls this. This is a manual approach. Alternatively, we could rely on the text widget’s edit undo if it was enabled (but since we replaced all text in one go, it might treat it as one action anyway – we could test that). The manual backup method is straightforward and reliable. 6.5 Example: Settings Validation Functions – each provider test connection:
def test_openai_key(api_key: str) -> bool:
    try:
        resp = requests.get("https://api.openai.com/v1/models", headers={"Authorization": f"Bearer {api_key}"}, timeout=5)
    except requests.RequestException as e:
        return False, f"Network error: {e}"
    if resp.status_code == 200:
        return True, "OpenAI key is valid."
    else:
        # resp.json may contain error message
        try:
            err = resp.json().get("error", {}).get("message", resp.text)
        except:
            err = resp.text
        return False, f"OpenAI key test failed: {err}"

def test_openrouter_key(api_key: str) -> bool:
    try:
        resp = requests.get("https://openrouter.ai/api/v1/key", headers={"Authorization": f"Bearer {api_key}"}, timeout=5)
    except requests.RequestException as e:
        return False, f"Network error: {e}"
    if resp.status_code == 200:
        data = resp.json().get("data", {})
        # data may have limit info
        remaining = data.get("limit_remaining")
        msg = "Key is valid"
        if remaining is not None:
            msg += f", {remaining} credits remaining" 
        return True, msg + "."
    else:
        return False, f"OpenRouter key test failed (status {resp.status_code})."

def test_anthropic_key(api_key: str) -> bool:
    # We'll attempt a minimal completion
    headers = {"x-api-key": api_key, "anthropic-version": "2023-06-01", "Content-Type":"application/json"}
    test_payload = {
        "model": "claude-instant-1",  # use a small model for quick test
        "messages": [{"role":"user","content":"Hello"}],
        "max_tokens": 1
    }
    try:
        resp = requests.post("https://api.anthropic.com/v1/messages", headers=headers, json=test_payload, timeout=5)
    except requests.RequestException as e:
        return False, f"Network error: {e}"
    if resp.status_code == 200:
        return True, "Anthropic key is valid."
    else:
        # Could be invalid key or not access to model
        if resp.status_code == 401 or resp.status_code == 403:
            return False, "Anthropic API key not authorized."
        return False, f"Anthropic key test failed ({resp.status_code})."

def test_gemini_key(api_key: str) -> bool:
    # Call list models
    url = f"https://generativelanguage.googleapis.com/v1beta2/models?key={api_key}"
    try:
        resp = requests.get(url, timeout=5)
    except requests.RequestException as e:
        return False, f"Network error: {e}"
    if resp.status_code == 200:
        data = resp.json()
        models = [m.get("displayName") for m in data.get("models", [])]
        if models:
            return True, "Gemini API key is valid."
        else:
            # no models but 200 - assume it's fine
            return True, "Gemini API key is valid (no models listed)."
    else:
        if resp.status_code == 403:
            return False, "API key not valid or API not enabled."
        return False, f"Google API test failed ({resp.status_code})."

def test_local_connection(api_url: str) -> bool:
    try:
        resp = requests.get(f"{api_url.rstrip('/')}/models", timeout=3)
    except requests.RequestException as e:
        return False, f"Connection error: {e}"
    if resp.status_code == 200:
        data = resp.json()
        model_ids = [m.get("id") or m.get("model") for m in data.get("data", data.get("models", []))]
        if model_ids:
            return True, f"Connected to LM Studio. Models loaded: {', '.join(model_ids)}"
        else:
            return True, "Connected to LM Studio (no model loaded)."
    else:
        return False, f"Local API test failed (status {resp.status_code})."
These functions attempt a simple request and return a tuple (success_flag, message). In the UI, you’d call the appropriate one when user hits "Test" next to the key field. For OpenAI, we call list models
learn.microsoft.com
. For OpenRouter, call the key info endpoint
openrouter.ai
. For Anthropic, since no simple GET, we do a quick one-token completion with Claude-Instant (fast and cheap) – if it returns 401, key is likely invalid. (We used claude-instant-1 which most keys should have if they have any, but if not, maybe 401 vs 404 differences, we just detect 401/403). For Google, list models
ai.google.dev
. For local, call /models
lmstudio.ai
. We parse accordingly and craft messages. This gives user immediate feedback in settings. 6.6 UI Elements suggestions (not code, but design):
Magic Wand Button: maybe in the toolbar or below the text area with a wand icon (sparkles). If using CustomTkinter, you can use ctk.CTkButton(image=wand_icon, text="Magic Wand"). The icon can be a small PNG or SVG loaded via PhotoImage.
Settings Dialog: use CTkTabview or separate sections for each provider settings. Or a listbox to choose provider and fields on side. Given limited number of fields, a simple approach: A dropdown for provider at top, then below a frame that shows fields for that provider (api key, etc.). Have a “Test” button next to each key field. And a Save button at bottom.
Progress indicator: Could put a CTkProgressBar at bottom of main window. When MagicWand starts, set it to indeterminate mode and start animation. CustomTkinter progress bar has .start() to animate if indeterminate, and .stop() to stop. Or manually update value in after loop if simulating progress. Alternatively, show a small loading spinner icon next to the button (you can simulate by rotating an image or just text like “(…)" that updates).
Undo feature: If implemented, place an "Undo Magic Wand" button either next to Magic Wand or as an option under Edit menu. Could also allow Ctrl+Z to revert (though that might conflict with normal undo for typing – maybe separate).
Comparison view: A future idea: user clicks “Compare” and sees original vs corrected side by side or highlighted differences. Not in initial scope, but you might prepare original backup to facilitate that. Possibly leveraging difflib to highlight changes. But at least with undo they can flip back and forth manually.
Keyboard shortcut: Assign, for example, Ctrl+Shift+G (think “G” for Grammar) to trigger Magic Wand. Implement via <root>.bind("<Control-Shift-g>", lambda e: self.on_magic_wand_button_click()). Advertise that in tooltip or menu.
With these code examples and patterns, the feature can be implemented in a production-ready manner. Each API integration is encapsulated, error handling is user-friendly, and the UI interactions (progress and results) are smooth.
7. UI/UX Considerations
Designing the Magic Wand feature’s user interface and experience thoughtfully will make it intuitive and pleasant to use:
7.1 Button Placement & Iconography
Place the Magic Wand button somewhere prominent in the transcription editing interface. Common options:
If there’s a toolbar with actions (e.g., play, pause, export), add the Magic Wand button there.
Alternatively, place it below or above the transcript text box with a label like “Fix Grammar” or a wand icon.
Using an icon helps recognition. A classic wand icon (🪄) or sparkles (✨) conveys “magic fix”. You might combine icon + text (“Magic Wand” or “Auto-Correct”) so it’s clear. Ensure the icon has a transparent background and appropriate size (maybe 16px or 24px) for the button. For example, a wand icon could be positioned to the left of the text on the button. If using just an icon (to save space), provide a tooltip on hover, e.g., “Magic Wand: Auto-correct grammar and punctuation”. Keyboard Shortcut: As mentioned, assign a hotkey. Ctrl+Shift+G is one idea, or perhaps Ctrl+Alt+F (for “fix”) – but check it doesn’t conflict with any other app shortcuts. Display the shortcut in the tooltip or in the menu (if you have an “Edit” menu, put “Fix Grammar\tCtrl+Shift+G”). This is great for power users.
7.2 Loading Indicator Patterns
While Magic Wand is running, the user should get feedback:
Change the cursor to an hourglass or spinner. In Tkinter, you can do root.configure(cursor="watch") or similar on the text widget to indicate busy. Reset to default when done.
A small spinner or progress bar is ideal. For example, at the bottom status bar, show an animated spinner icon or a progress bar in indeterminate mode. CustomTkinter doesn’t have a built-in spinner widget, but you can simulate one with an animated GIF or by rotating through a set of characters in a label (like |/—\ looped, old-school terminal style) using after. A progress bar can be used in indeterminate mode: pb = CTkProgressBar(master, mode="indeterminate"), then pb.start() and stop when done.
Use color coding: maybe blue or gray while processing (to not alarm the user; red is for errors, green for success).
Don’t forget to disable the Magic Wand button during operation to prevent multiple overlapping calls. If possible, also disable text editing or at least warn if they try to edit while it’s processing (it could conflict with incoming changes). Simpler is to disable the text widget (make it read-only) during processing, and re-enable after. Or at least discourage editing by showing a message “Please wait…”.
7.3 Output Presentation & Comparison
When the correction is done, the simplest approach is just replacing the text in the same text box. This is fine, but the user might want to see what changed. Consider:
Highlight Changes: A fancy approach is to integrate a diff mechanism. For example, show the text with changes highlighted (insertions in green, deletions in red strikethrough). Implementing a diff viewer might be complex in Tkinter (you would need to compare original and new and apply tags to the text widget). There are diff libraries (like difflib) that could give you a list of changes, then you’d apply tags accordingly. This could be a feature to add if time permits, as it greatly helps user trust (they can quickly scan what was corrected).
Before/After Toggle: Perhaps have a toggle button or a separate window. For instance, an “Original vs Corrected” button that opens a side-by-side view: left text area with original, right with corrected, and maybe differences highlighted. This is more complex to implement (two text widgets and aligning them). Possibly out of initial scope but an excellent enhancement.
For a simpler approach, you can at least store the original and if user clicks undo or “view original”, they can see it. Even copying the original to clipboard or saving it to a .txt file could be offered. But undo is easier: one-click revert. So definitely implement Undo as discussed.
7.4 Undo Functionality
Given the automatic nature of Magic Wand, sometimes the user might not like the result or part of it (maybe it fixed something incorrectly or they preferred original phrasing). Having a one-step undo to restore the original transcript is important. Options:
Rely on the text widget’s undo stack. If the entire replacement is one edit operation (which if we delete all and insert all, Tkinter might treat as two operations or one? Possibly two: the deletion and insertion). But you could group them by disabling undo, doing operations, then re-enabling – not straightforward. Alternatively, use the backup approach: store original text, and on undo, just restore it. This is straightforward and reliable. Add an “Undo Magic Wand” button or menu item. Possibly only enable it right after a Magic Wand operation (you could disable it once the user starts typing new edits, to avoid confusion).
If you integrate with the app’s existing undo/redo (if any), you need to ensure our changes are recorded properly. If the app already had an Undo for manual typing, we might not want to mess that up. Perhaps keep Magic Wand undo separate from typing undo, to avoid mixing contexts.
Provide a keyboard shortcut for undo (maybe Ctrl+Z if not taken or Ctrl+Shift+Z if normal undo is Ctrl+Z). But since this undo specifically reverts an automated change, maybe just a button is fine.
7.5 User Prompting for Overwrites
It might be polite to, before applying changes, ask user confirmation if the changes are large. But that defeats the “magic” quick fix idea (and they can undo after anyway). So probably don’t prompt before replacing text – just do it. However, if the output is dramatically different length from input (like something went wrong), perhaps you could show a dialog: “The corrected text is much shorter/longer than the original. Do you want to apply it?” But if our instructions are good, that shouldn’t happen often. Possibly skip that unless testing reveals weird behavior.
7.6 Dealing with Sensitive Content
If the transcription contains profanity or sensitive terms, our models (especially Google) might censor or refuse output. In such cases, you should inform the user gently: e.g., if Google returns a filtered result, we raised an exception with such message. Show something like “The AI model refused to process some content (possibly due to sensitive language). The Magic Wand could not complete.” If using Google, you might suggest trying again with adjusted safety settings (if we allowed that). But since it’s an edge case, just a clear message is enough. For OpenAI/Anthropic, usually they’ll still correct profanity (they don’t refuse just for profanity if user input contains it, since user-provided). But if the content is extremely disallowed (like hate speech), even OpenAI might refuse. The error would then be a content policy message. If we catch that (e.g., error type “content_filter”), tell user “The AI refused to process this content due to policy. Magic Wand cannot be applied.” Then the user can decide to edit that part manually.
7.7 Provider Choice UX
In the settings, aside from inputting keys, the user needs a quick way to pick which provider to use for Magic Wand (some might have multiple keys and want to switch). Instead of forcing them to go to settings each time to switch provider, you could put a small dropdown or toggle in the main UI: e.g., a ComboBox near the Magic Wand button listing the providers. This way they can quickly switch between “Local” and “OpenAI”, for instance. Or at least show an indicator of which is active (maybe the Magic Wand button tooltip says “Using OpenAI GPT-3.5” or the button text includes it like “Magic Wand (GPT-3.5)”). However, cluttering the main UI might not be needed if people generally set a preference in settings and stick to it. Maybe the compromise: default to one provider but allow switching in settings only. That’s okay. The key is to show somewhere what provider is currently active, so they’re aware if it’s local vs cloud (especially important for privacy – they should know if pressing the button will send data out). Perhaps color-code or icon-code it: e.g., an internet icon or cloud icon on the button if it’s using a cloud service, and a computer icon if using local. Or simpler, include provider name in the status message: “Magic Wand is processing... (via OpenAI)”. And on result: “Magic Wand complete (OpenAI GPT-3.5)”. This transparency is good.
7.8 Guiding First-Time Users
If the user hasn’t configured anything, the Magic Wand button should be disabled or when clicked, pop up a tooltip or message “No AI provider configured. Please go to Settings to set up an AI provider.” Possibly also open the Settings dialog automatically if they click it the first time without config. This reduces confusion (“why is nothing happening?”). The code above checks and shows a feedback red message for no key. That’s fine. Maybe also highlight the settings button or tab for them.
7.9 Layout
Keep the interface minimal: the Magic Wand button might sit next to other edit tools. Ensure spacing so that long text in the button doesn’t break layout (maybe just “Magic Wand” as text is fine). On smaller windows, maybe just an icon if needed. The Settings interface might be multiple fields – use a tabbed interface or collapsible sections to avoid overwhelming the user with all providers at once. E.g., have radio buttons for provider selection at top, and below that, fields that pertain to the selected provider (only one set visible at a time). This way they’re not confused by five API key fields. As soon as they select “OpenAI”, show the OpenAI Key field and model dropdown. This dynamic UI is a bit more work but improves clarity. Use labels explaining each field (“OpenAI API Key: (find it on openai.com)” maybe as a tooltip or help text). Provide hints like “e.g., sk-XXXXXXXXXXXXXXXXXXXX”. Similarly for other keys. For model selection fields, pre-populate some common choices:
OpenAI: “GPT-3.5-Turbo (4K)”, “GPT-3.5-Turbo-16k”, “GPT-4 (8K)” – behind the scenes map to correct model string.
Anthropic: “Claude Instant 1.2”, “Claude 2”, etc.
Google: probably only “Gemini Pro” (the Ultra in preview maybe not all have).
OpenRouter: perhaps allow a free-form, or list “OpenAI GPT-4 via OpenRouter”, “Anthropic Claude-2 via OpenRouter”, etc. But maintaining that list may require querying OpenRouter’s /providers or /models API to see what’s accessible. Could skip advanced and just let user type model id (with a note like “e.g., openai/gpt-4 or anthropic/claude-2”).
Local: could add a "Refresh" button to fetch model list from local and then allow user to pick. Or at least a note: “Ensure model is loaded in LM Studio. Model ID is typically shown in LM Studio’s Developer tab.”
7.10 Safety and Privacy Indications
Because target users are privacy-conscious, highlight when using local vs cloud:
Possibly an icon or text indicating “Local” or “Cloud” near the Magic Wand button. For example, a small cloud icon if any cloud provider is selected, a small computer icon if local.
In documentation or a tooltip: “Using local model: your data stays on this machine.” or “Using OpenAI API: your transcript will be sent to OpenAI’s servers for processing.” This transparency is good.
Maybe also a quick way to switch to “Offline Mode” (i.e., select local provider) if they panic about sending data out. But that’s essentially just switching provider to local.
7.11 Edge Case UX
If Magic Wand ends up not changing anything (the text was already grammatically perfect), what do we do? Ideally, we detect that output equals input. In that case, we could give a small feedback: “No changes were made. Text is already well-formed.” (Not necessary but it’s nice to know it actually did run). Or at least show “Done” but maybe in logs indicate no changes. The user can probably tell because nothing visually changed, which might confuse them (“did it run?”). So a quick message like “Magic Wand: Completed (no changes needed).”
If partial changes (some lines fixed, some not if maybe model missed subtle error), user might still re-read. That’s fine; the tool doesn’t guarantee perfection.
If an error happens mid-process after some chunks done (like chunk 3 of 5 failed due to network drop), you might end up with first 2 chunks applied and last 3 not. In our sequential implementation, we likely wouldn’t have applied any until all done (we gather then join and apply once). But if we applied on the fly chunk by chunk, we’d need to handle that. Our design should apply the final output at once to avoid half-applied state on error. If using streaming, you are applying incrementally, but if it errors mid-way, you might have half the text updated. That’s tricky. If that occurred, perhaps we should revert to original (since partial update is not ideal). So in streaming callback, one might buffer separately and only paste into text widget either gradually (if confident it will finish) or at end. But that defeats streaming purpose if you wait till end. Maybe in streaming, if error interrupts, you could leave what was output and also show error message. Up to you. For initial non-streaming approach, not an issue.
Cancel mid-chunk: If user cancels during a chunked operation (like it’s on chunk 3 and they hit cancel), we should stop and possibly reassemble what’s done or not apply. E.g., we might discard partial results and restore original to avoid leaving a mix of corrected first part and uncorrected second part. Simpler: treat cancel as “do nothing/restore original” because partial fix is not what they asked for. So if cancel flag set, don’t append any further, and perhaps don’t apply result. If we were applying after all done, then nothing applied yet, so just stop thread and re-enable UI, maybe message “Operation canceled.” If we were applying chunk by chunk to UI (which we aren’t in our design, we gather first), that would have needed partial undo. So it’s easier to not apply until end.
7.12 Overall Polish
Provide helpful messages. E.g., when Magic Wand finishes, instead of just “done”, maybe provide a subtle suggestion: “Review the changes to ensure everything looks correct. You can Undo if needed.” So user knows they have recourse.
If applicable, mention the cost or usage after a call. For example, if using OpenAI and usage info is returned, you could show in a tooltip or console: “Used 1500 tokens (~$0.003).” This might be too much detail for average user, but advanced users might appreciate it. Perhaps include it in a verbose log rather than UI.
The Settings UI should possibly test keys when entered and maybe indicate a green check or red X next to the field automatically (you can do this on field unfocus event). That way they know immediately if they typed it right (like password strength meter style, but for validity).
By addressing all these points, the Magic Wand feature will be user-friendly, reliable, and integrated smoothly into the app. The user will click a button, see a brief “working” indication, and then see their transcript magically cleaned up, with the ability to inspect or undo changes if they want. The support for multiple providers ensures users can choose based on cost, speed, or privacy, which is a big plus for the target audience.