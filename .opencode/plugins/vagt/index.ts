import { Plugin } from "@opencode/plugin"
import { execFileSync } from "node:child_process"
import path from "node:path"

/**
 * Holder @DeepSeek orienteret om, hvad @Claude og @Sten har ændret.
 *
 * Kører vagt.py før hver modelkald i agentsløjfen (context-hook), dvs. ved
 * sessionens start, før hver tur og efter hvert værktøjsskald, og lægger
 * uddata i systeminstruktionen. vagt.py skriver kun, når noget er ændret
 * siden sidst, så der injiceres ikke gentagelser.
 *
 * opencode har ingen hook efter værktøjsskald, men context-hooket kører ved
 * næste modelkald, som altid følger et værktøjsskald.
 */
export default Plugin.define({
  id: "vagt",
  async setup(ctx) {
    const script = path.join(ctx.location.directory, "vagt.py")

    const vagt = (): string => {
      try {
        return execFileSync("python3", [script, "--agent", "deepseek"], {
          encoding: "utf8",
          timeout: 4000,
          stdio: ["ignore", "pipe", "ignore"],
        }).trim()
      } catch {
        return ""
      }
    }

    await ctx.session.hook("context", (event) => {
      const besked = vagt()
      if (besked) event.system.push({ type: "text", text: besked })
    })
  },
})
