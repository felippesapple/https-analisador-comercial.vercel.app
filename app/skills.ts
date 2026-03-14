export type SkillProfile = {
  title: string;
  specialties: string[];
  tools: string[];
};

export const skillProfile: SkillProfile = {
  title: "Especialista em analises de dados e rateio de metas",
  specialties: [
    "Excel avancado",
    "Python para automacao",
    "Analises de dados",
    "Rateio de metas",
    "Front end",
    "Back end",
  ],
  tools: ["Excel", "Python", "SQL", "TypeScript"],
};

export const formatProfile = (profile: SkillProfile): string => {
  return [
    profile.title,
    `Especialidades: ${profile.specialties.join(", ")}`,
    `Ferramentas: ${profile.tools.join(", ")}`,
  ].join(" | ");
};
