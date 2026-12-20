//! Lecteur GEDCOM minimal (std seulement).
//!
//! gedcom FICHIER.ged          liste les individus
//! gedcom FICHIER.ged @X@      affiche une personne, ses parents et ses enfants
//! gedcom @X@                  idem, sur le fichier par défaut

use std::collections::HashMap;
use std::env;
use std::fs;
use std::process;

const DEFAUT: &str = "/home/clemdup7/Documents/projet-arbre/arbre/arbre_verifie.ged";

#[derive(Default)]
struct Evenement {
    date: String,
    lieu: String,
}

#[derive(Default)]
struct Personne {
    xref: String,
    nom: String,
    naissance: Evenement,
    deces: Evenement,
    famc: Vec<String>,
    fams: Vec<String>,
}

#[derive(Default)]
struct Famille {
    husb: String,
    wife: String,
    chil: Vec<String>,
}

#[derive(Default)]
struct Arbre {
    ordre: Vec<String>, // xrefs INDI dans l'ordre du fichier
    personnes: HashMap<String, Personne>,
    familles: HashMap<String, Famille>,
}

enum Courant {
    Aucun,
    Individu(String),
    Famille(String),
}

fn lire(chemin: &str) -> Result<Arbre, String> {
    let octets = fs::read(chemin).map_err(|e| format!("lecture de {chemin} impossible : {e}"))?;
    let brut = String::from_utf8_lossy(&octets);
    let texte = brut.strip_prefix('\u{feff}').unwrap_or(&brut);

    let mut arbre = Arbre::default();
    let mut courant = Courant::Aucun;
    let mut evt: &str = ""; // "BIRT", "DEAT" ou "" : événement en cours

    for ligne in texte.lines() {
        // ligne = niveau [@xref@] TAG [valeur]
        let Some((niveau, reste)) = ligne.trim_start().split_once(' ') else { continue };
        let Ok(niveau) = niveau.parse::<u32>() else { continue };
        let (xref, reste) = if reste.starts_with('@') {
            reste.split_once(' ').unwrap_or((reste, ""))
        } else {
            ("", reste)
        };
        let (tag, valeur) = reste.split_once(' ').unwrap_or((reste, ""));

        if niveau == 0 {
            evt = "";
            courant = match tag {
                "INDI" if !xref.is_empty() => {
                    arbre.ordre.push(xref.to_string());
                    arbre.personnes.insert(xref.to_string(), Personne { xref: xref.to_string(), ..Default::default() });
                    Courant::Individu(xref.to_string())
                }
                "FAM" if !xref.is_empty() => {
                    arbre.familles.insert(xref.to_string(), Famille::default());
                    Courant::Famille(xref.to_string())
                }
                _ => Courant::Aucun,
            };
            continue;
        }

        if niveau == 1 {
            evt = match tag {
                "BIRT" => "BIRT",
                "DEAT" => "DEAT",
                _ => "",
            };
        }

        match &courant {
            Courant::Individu(x) => {
                let Some(p) = arbre.personnes.get_mut(x) else { continue };
                match (niveau, tag) {
                    (1, "NAME") => p.nom = nettoyer_nom(valeur),
                    (1, "FAMC") => p.famc.push(valeur.to_string()),
                    (1, "FAMS") => p.fams.push(valeur.to_string()),
                    (2, "DATE") | (2, "PLAC") => {
                        let ev = match evt {
                            "BIRT" => &mut p.naissance,
                            "DEAT" => &mut p.deces,
                            _ => continue,
                        };
                        if tag == "DATE" {
                            ev.date = valeur.to_string();
                        } else {
                            ev.lieu = valeur.to_string();
                        }
                    }
                    _ => {}
                }
            }
            Courant::Famille(x) => {
                let Some(f) = arbre.familles.get_mut(x) else { continue };
                match (niveau, tag) {
                    (1, "HUSB") => f.husb = valeur.to_string(),
                    (1, "WIFE") => f.wife = valeur.to_string(),
                    (1, "CHIL") => f.chil.push(valeur.to_string()),
                    _ => {}
                }
            }
            Courant::Aucun => {}
        }
    }
    Ok(arbre)
}

/// « Jean /DUPIN/ » -> « Jean DUPIN »
fn nettoyer_nom(brut: &str) -> String {
    brut.replace('/', " ").split_whitespace().collect::<Vec<_>>().join(" ")
}

fn fmt_ev(e: &Evenement) -> String {
    [e.date.as_str(), e.lieu.as_str()]
        .into_iter()
        .filter(|s| !s.is_empty())
        .collect::<Vec<_>>()
        .join(" ")
}

/// « @P0001@  Prénoms NOM  (° date lieu – † date lieu) »
fn resume(p: &Personne) -> String {
    let mut s = format!("{}  {}", p.xref, p.nom);
    let mut dates = Vec::new();
    let naiss = fmt_ev(&p.naissance);
    let deces = fmt_ev(&p.deces);
    if !naiss.is_empty() {
        dates.push(format!("° {naiss}"));
    }
    if !deces.is_empty() {
        dates.push(format!("† {deces}"));
    }
    if !dates.is_empty() {
        s += &format!("  ({})", dates.join(" – "));
    }
    s
}

fn decrire(arbre: &Arbre, xref: &str) -> String {
    match arbre.personnes.get(xref) {
        Some(p) => resume(p),
        None => format!("{xref}  (non défini dans le fichier)"),
    }
}

fn afficher_personne(arbre: &Arbre, xref: &str) -> Result<(), String> {
    let p = arbre.personnes.get(xref).ok_or_else(|| format!("{xref} introuvable"))?;
    println!("{}", resume(p));

    println!("Parents :");
    let mut parents = Vec::new();
    for fam in &p.famc {
        if let Some(f) = arbre.familles.get(fam) {
            for (role, x) in [("père", &f.husb), ("mère", &f.wife)] {
                if !x.is_empty() {
                    parents.push(format!("  {role} : {}", decrire(arbre, x)));
                }
            }
        }
    }
    if parents.is_empty() {
        println!("  (aucun)");
    }
    parents.iter().for_each(|l| println!("{l}"));

    println!("Enfants :");
    let enfants: Vec<&String> = p
        .fams
        .iter()
        .filter_map(|fam| arbre.familles.get(fam))
        .flat_map(|f| f.chil.iter())
        .collect();
    if enfants.is_empty() {
        println!("  (aucun)");
    }
    enfants.iter().for_each(|c| println!("  {}", decrire(arbre, c)));
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    let (fichier, cible) = match args.as_slice() {
        [] => (DEFAUT.to_string(), None),
        [a] if a.starts_with('@') => (DEFAUT.to_string(), Some(a.clone())),
        [f] => (f.clone(), None),
        [f, x, ..] => (f.clone(), Some(x.clone())),
    };

    let arbre = lire(&fichier).unwrap_or_else(|e| {
        eprintln!("gedcom: {e}");
        process::exit(1);
    });

    let resultat = match cible {
        None => {
            for p in arbre.ordre.iter().filter_map(|x| arbre.personnes.get(x)) {
                println!("{}", resume(p));
            }
            Ok(())
        }
        Some(x) => {
            let x = if x.starts_with('@') { x } else { format!("@{x}@") };
            afficher_personne(&arbre, &x)
        }
    };
    if let Err(e) = resultat {
        eprintln!("gedcom: {e}");
        process::exit(1);
    }
}
