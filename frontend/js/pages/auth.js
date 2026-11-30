import { api, getSession, safeNext, supabase } from "../api.js";
import { KEYS, load, save } from "../store.js";
import { $, action, run, toast } from "../ui.js";

const params = new URLSearchParams(location.search);
const asStudio = params.get("role") === "studio";
let mode = params.get("mode") === "signup" ? "signup" : "signin";

const form = $("#auth-form");
const forgotForm = $("#forgot-form");
const recoveryForm = $("#recovery-form");
const flow = params.get("mode");
const isRecovery = flow === "recovery";
const isForgot = flow === "forgot";
let recoveryReady = false;

for (const [selector, password] of [
  ["#show-password", form.elements.password],
  ["#show-new-password", recoveryForm.elements.password],
]) {
  $(selector).addEventListener("change", (event) => {
    password.type = event.currentTarget.checked ? "text" : "password";
  });
}

if (isRecovery) {
  supabase.auth.onAuthStateChange((event, session) => {
    if (event !== "PASSWORD_RECOVERY" || !session) return;
    recoveryReady = true;
    recoveryForm.hidden = false;
    $("#subtitle").textContent = "";
  });
}

forgotForm.addEventListener("submit", action(async () => {
  const redirectTo = new URL("auth.html?mode=recovery", location.href).href;
  const { error } = await supabase.auth.resetPasswordForEmail(forgotForm.elements.email.value.trim(), { redirectTo });
  if (error) throw new Error("The reset request could not be sent. Try again later.");
  const status = $("#reset-status");
  status.textContent = "If this email has an account, check your inbox for a password reset link.";
  status.hidden = false;
}));

recoveryForm.addEventListener("submit", action(async () => {
  if (!recoveryReady) return;
  const { error } = await supabase.auth.updateUser({ password: recoveryForm.elements.password.value });
  if (error) throw new Error(error.message);
  recoveryReady = false;
  recoveryForm.hidden = true;
  $("#subtitle").textContent = "Password updated. Return to sign in with your new password.";
  const { error: signOutError } = await supabase.auth.signOut({ scope: "local" });
  if (signOutError) throw new Error(signOutError.message);
}));

function render() {
  form.hidden = isForgot || isRecovery;
  $("#auth-actions").hidden = form.hidden;
  $("#recovery-actions").hidden = !form.hidden;
  forgotForm.hidden = !isForgot;
  if (isForgot || isRecovery) {
    $("#title").textContent = isForgot ? "Reset your password" : "Choose a new password";
    $("#subtitle").textContent = isRecovery ? "Open the reset link from your email to continue." : "";
    return;
  }
  const signup = mode === "signup";
  $("#forgot-password").hidden = signup;
  $("#title").textContent = signup ? (asStudio ? "Create your studio" : "Create your account") : "Sign in";
  $("#subtitle").textContent = load(KEYS.draft) && !asStudio ? "Sign in or create an account to save your plan." : "";
  $("#submit").textContent = signup ? "Create account" : "Sign in";
  $("#switch").textContent = signup ? "I already have an account" : "Create an account";
  $("#studio-field").hidden = !(signup && asStudio);
  form.elements.studio.required = signup && asStudio;
  form.elements.password.autocomplete = signup ? "new-password" : "current-password";
}

// Where the confirmation email returns to. Carries the invite token, which localStorage would lose on another device.
function confirmationUrl() {
  const back = new URL(location.href);
  const invite = load(KEYS.invite);
  if (invite) back.searchParams.set("invite", invite);
  return back.href;
}

// Finishes whatever the visitor started before they had an account, then sends them on.
async function afterSignIn() {
  const pendingStudio = load(KEYS.pendingStudio);
  if (pendingStudio) {
    await api("/v1/studios", { method: "POST", body: { name: pendingStudio } }).catch((error) => {
      if (error.status !== 409) throw error; // 409: they already own a studio
    });
    save(KEYS.pendingStudio, null);
  }
  // From the confirmation link's URL first: it may be opened in a browser that never saw the invite page.
  const invite = params.get("invite") ?? load(KEYS.invite);
  if (invite) {
    try {
      await api(`/v1/invites/${encodeURIComponent(invite)}/accept`, { method: "POST" });
    } catch (error) {
      if (error.status === 403) {
        // Signed in with an address the invitation was not sent to: let them sign in again with the right one.
        save(KEYS.invite, invite);
        await supabase.auth.signOut(); // stays on this page, unlike signOut(), so the reason stays visible
        throw error;
      }
      if (![404, 409, 422].includes(error.status)) throw error; // a stale invite must not block sign-in
    }
    save(KEYS.invite, null);
  }
  const next = safeNext(params.get("next"));
  if (next) return location.replace(next);
  if (load(KEYS.draft)) return location.replace("editor.html");
  const me = await api("/v1/me");
  location.replace(me.memberships.length ? "studio.html" : "projects.html");
}

form.addEventListener(
  "submit",
  action(async () => {
    const { email, password, studio } = Object.fromEntries(new FormData(form));
    if (mode === "signin") {
      const { error } = await supabase.auth.signInWithPassword({ email, password });
      if (error) throw new Error(error.message);
      return afterSignIn();
    }
    const { data, error } = await supabase.auth.signUp({
      email,
      password,
      options: { emailRedirectTo: confirmationUrl() },
    });
    if (error) throw new Error(error.message);
    if (asStudio) save(KEYS.pendingStudio, studio.trim());
    if (data.session) return afterSignIn();
    toast("Check your email for a confirmation link, then come back and sign in.");
    mode = "signin";
    render();
  }),
);

$("#switch").addEventListener("click", () => {
  mode = mode === "signup" ? "signin" : "signup";
  render();
});

render();
run(async () => {
  if (!isForgot && !isRecovery && await getSession()) await afterSignIn();
});
