/-!
# IlPension.Basic: core types for formalised Israeli pension legislation

The law as plain Lean values, citation faults as data, and checks as
decidable functions whose results are proved directly by the Lean kernel.
Core Lean 4 only, no Mathlib.

Modelled directly on `IlLaw.Basic` in `matanpaul/lean-israel-law`.
-/

namespace IlPension

/-- One numbered subdivision inside a section, as a path of labels
    joined by `/`, for example `"(א)"` for a subsection (סעיף קטן)
    and `"(א)/(1)"` for a paragraph (פסקה) inside it. -/
abbrev Sub := String

/-- Regulatory layer of a pension instrument in Israel. -/
inductive Layer where
  /-- Primary Knesset legislation (חוק / פקודה). -/
  | statute
  /-- Secondary regulations (תקנות). -/
  | regulation
  /-- Minister of Labor extension order (צו הרחבה). -/
  | extensionOrder
  /-- Capital Market Authority circular (חוזר רשות שוק ההון). -/
  | circular
  deriving DecidableEq, Repr

/-- One section (סעיף) of an instrument.
    `ctx` is `"body"` or `"schN"` for the Nth schedule (תוספת).
    `label` is the section number as printed, for example `"1"`, `"6"`, `"45א"`, `"3(ה3)"`. -/
structure Section where
  ctx : String
  label : String
  subs : List Sub
  deriving DecidableEq, Repr

/-- A decoded internal reference to a section of the same instrument.
    `position` is a witness index into `Instr.sections`. -/
structure SectionRef where
  site : String
  targetCtx : String
  label : String
  position : Nat
  deriving DecidableEq, Repr

/-- An external reference to another instrument in the catalog.
    `targetIndex` is a witness index into the catalog title list. -/
structure ExternalRef where
  site : String
  targetTitle : String
  targetSection : String
  targetIndex : Nat
  deriving DecidableEq, Repr

/-- One consolidated pension instrument as structural data. -/
structure Instr where
  id : String
  title : String
  titleEn : String
  layer : Layer
  sourceUrl : String
  sections : List Section
  internalRefs : List SectionRef
  externalRefs : List ExternalRef
  deriving DecidableEq, Repr

/-- Return `(site, targetCtx, label)` for each failed internal lookup.
    A matching section number in another schedule or in the body
    cannot validate a proposed witness position. -/
def internalFaults (i : Instr) : List (String × String × String) :=
  i.internalRefs.filterMap fun r =>
    let matchesTarget := match i.sections[r.position]? with
      | some s => s.ctx == r.targetCtx && s.label == r.label
      | none => false
    if matchesTarget then none else some (r.site, r.targetCtx, r.label)

/-- External references that do not resolve against the instrument
    title index: the index position carried by the reference must hold
    exactly the title it names. -/
def externalFaults (index : List String) (i : Instr) : List (String × String × String) :=
  i.externalRefs.filterMap fun r =>
    if index[r.targetIndex]? == some r.targetTitle then none
    else some (r.site, r.targetTitle, r.targetSection)

-- Kernel self-test: valid vs. invalid internal witnesses.
example : internalFaults
    ⟨"test-1", "חוק לדוגמה", "Sample Law", .statute, "",
      [⟨"body", "6", ["(א)", "(ד)", "(ה)"]⟩, ⟨"sch1", "6", []⟩],
      [⟨"body:6", "body", "6", 0⟩,
       ⟨"body:6", "sch1", "6", 1⟩,
       ⟨"body:6", "body", "6", 1⟩,
       ⟨"body:6", "body", "7", 0⟩],
      []⟩ =
    [("body:6", "body", "6"), ("body:6", "body", "7")] := by
  decide +kernel

end IlPension
