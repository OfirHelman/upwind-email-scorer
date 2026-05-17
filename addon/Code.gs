// Backend configuration.
// BACKEND_URL must point to your deployed Flask backend.
// The auth token is read from Script Properties at runtime (set via Apps Script UI).
const BACKEND_URL = "https://basically-manlike-impulsive.ngrok-free.dev/api/v1/analyze";

function onGmailMessageOpen(e) {
  GmailApp.setCurrentMessageAccessToken(e.gmail.accessToken);
  const message = GmailApp.getMessageById(e.gmail.messageId);

  const subject = message.getSubject() || "";
  const from = message.getFrom() || "";
  const replyTo = message.getReplyTo() || null;
  const bodyHtml = (message.getBody() || "").substring(0, 150000);

  const result = callBackend({ subject, from, replyTo, bodyHtml });
  return [buildCard(result)];
}

function callBackend({ subject, from, replyTo, bodyHtml }) {
  const token = PropertiesService.getScriptProperties().getProperty("ADDON_AUTH_TOKEN");
  if (!token) {
    return { error: "Auth token not configured." };
  }

  const payload = {
    subject: subject,
    from: from,
    reply_to: replyTo,
    body_html: bodyHtml,
  };

  const options = {
    method: "post",
    contentType: "application/json",
    headers: {
      "X-Addon-Token": token,
      "ngrok-skip-browser-warning": "true"
    },
    payload: JSON.stringify(payload),
    muteHttpExceptions: true,
  };

  try {
    const response = UrlFetchApp.fetch(BACKEND_URL, options);
    const code = response.getResponseCode();
    const text = response.getContentText();

    console.log("Backend response code:", code);
    console.log("Backend response (first 500 chars):", text.substring(0, 500));

    if (code !== 200) {
      return { error: "Backend returned " + code };
    }

    return JSON.parse(text);
  } catch (err) {
    console.log("Fetch threw exception:", err.toString());
    return { error: "Backend unreachable." };
  }
}

function buildCard(result) {
  const header = CardService.newCardHeader().setTitle("Upwind Email Scorer");
  const section = CardService.newCardSection();

  if (result.error) {
    section.addWidget(
      CardService.newTextParagraph().setText("<b>Error:</b> " + result.error)
    );
  } else {
    section.addWidget(
      CardService.newTextParagraph().setText(
        "<b>Score:</b> " + result.score + " / 100"
      )
    );
    section.addWidget(
      CardService.newTextParagraph().setText("<b>Verdict:</b> " + result.verdict)
    );
    if (result.llm_summary) {
      section.addWidget(
        CardService.newTextParagraph().setText("<b>Summary:</b> " + result.llm_summary)
      );
    }
  }

  return CardService.newCardBuilder().setHeader(header).addSection(section).build();
}
