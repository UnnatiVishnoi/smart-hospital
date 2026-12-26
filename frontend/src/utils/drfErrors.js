/**
 * Outils de traduction d'erreurs Django REST Framework (DRF) -> messages lisibles en français.
 *
 * Objectif: exploiter err.response.data (axios) pour afficher un message utile à l'utilisateur.
 */

const FIELD_LABELS = {
  nomUtilisateur: "Username",
  prenom: "First name",
  nomFamille: "Last name",
  email: "Email",
  role: "Role",
  actif: "Active account",
  motDePasse: "Password",
  motDePasse_confirmation: "Password confirmation",
};

function asStringArray(value) {
  if (value == null) return [];
  if (Array.isArray(value)) return value.map((v) => String(v));
  if (typeof value === "object") return [];
  return [String(value)];
}

function normalizeDrfErrorData(data) {
  if (!data || typeof data !== "object" || Array.isArray(data)) {
    return {};
  }
  const out = {};
  for (const [key, val] of Object.entries(data)) {
    out[key] = asStringArray(val);
  }
  return out;
}

function anyMatch(messages, regex) {
  return (messages || []).some((m) => regex.test(String(m)));
}

function isUniqueViolation(messages) {
  return anyMatch(
    messages,
    /(unique|already exists|already used|has already|existe d[eé]j[aà]|d[eé]j[aà] utilis[eé]|duplicate)/i
  );
}

function isRequiredViolation(messages) {
  return anyMatch(
    messages,
    /(this field is required|required|obligatoire|may not be blank|ne peut pas [eê]tre vide)/i
  );
}

function isInvalidEmail(messages) {
  return anyMatch(messages, /(valid email|email address|adresse e-?mail invalide)/i);
}

function isInvalidPk(messages) {
  return anyMatch(messages, /(invalid pk|does not exist|n'existe pas|invalide)/i);
}

function firstMeaningfulMessage(errors) {
  for (const key of Object.keys(errors)) {
    const msgs = errors[key];
    if (Array.isArray(msgs) && msgs.length) {
      return msgs[0];
    }
  }
  return null;
}

/**
 * Retourne un message en français adapté au POST /utilisateurs/.
 * Couvre notamment:
 * - nomUtilisateur déjà pris
 * - email déjà pris
 * - les deux à la fois
 * - champs requis manquants
 * - email invalide
 * - rôle invalide
 * - indisponibilité serveur
 */
export function getUserCreateErrorMessage(err) {
  const response = err?.response;

  if (!response) {
    return "Unable to contact the server. Check your connection or the API URL.";
  }

  const status = response.status;
  if (status >= 500) {
    return "Server error while creating the user. Please try again later.";
  }

  const data = response.data;
  const errors = normalizeDrfErrorData(data);

  // DRF peut renvoyer un format {detail: "..."}
  const detail = typeof data?.detail === "string" ? data.detail : null;

  const usernameErrors = errors.nomUtilisateur || [];
  const emailErrors = errors.email || [];

  const usernameTaken = isUniqueViolation(usernameErrors);
  const emailTaken = isUniqueViolation(emailErrors);

  if (usernameTaken && emailTaken) {
    return "This username and email are already in use.";
  }
  if (usernameTaken) {
    return "This username is already in use.";
  }
  if (emailTaken) {
    return "This email is already in use.";
  }

  if (isInvalidEmail(emailErrors)) {
    return "Invalid email address.";
  }

  const roleErrors = errors.role || [];
  if (roleErrors.length && isInvalidPk(roleErrors)) {
    return "Invalid role. Please select an existing role.";
  }

  // Erreurs mots de passe (si fournis) : mismatch / longueur
  const pwdConfirmErrors = errors.motDePasse_confirmation || [];
  if (anyMatch(pwdConfirmErrors, /(ne correspondent pas|do not match|correspond)/i)) {
    return "Passwords do not match.";
  }
  const pwdErrors = errors.motDePasse || [];
  if (anyMatch(pwdErrors, /(at least|minimum|short|trop court|min_length)/i)) {
    return "The password is too short.";
  }

  // Champs requis manquants
  const requiredFields = Object.entries(errors)
    .filter(([_, messages]) => isRequiredViolation(messages))
    .map(([field]) => FIELD_LABELS[field] || field);

  if (requiredFields.length) {
    // Petites améliorations d'UX
    if (requiredFields.length === 1) {
      return `The ${requiredFields[0]} field is required.`;
    }
    return `Missing required fields: ${requiredFields.join(", ")}.`;
  }

  // non_field_errors (ou autre)
  const nonField = errors.non_field_errors || [];
  if (nonField.length) {
    return nonField[0];
  }

  if (detail) {
    // On garde detail si déjà lisible. Sinon on met un fallback FR.
    if (/not found|not authenticated|permission/i.test(detail)) {
      return "Access denied or session expired.";
    }
    return detail;
  }

  const fallback = firstMeaningfulMessage(errors);
  if (fallback) {
    return `Unable to create the user: ${fallback}`;
  }

  return "Unable to create the user. Please check the information entered.";
}
