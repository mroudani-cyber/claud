import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import java.io.*;
import java.util.zip.*;

/**
 * Makes UnstableStory joinable WITHOUT the mod on the player's game.
 *
 * The story registers one custom item, unstablefarlands:serpentbound_compass. A
 * game without the mod doesn't know it and is kicked on join ("Received a registry
 * entry that is unknown to this client"). The compass is only a compass the story
 * points at the mission target, which a vanilla compass does just as well. So:
 *   ModItems.register(...) -> returns the vanilla compass (nothing is registered)
 *   ModItems.init()        -> no-op (it only added the item to a creative tab)
 * Nothing else in the story changes.
 *
 * Usage: java PatchStory in.jar out.jar
 */
public class PatchStory {
    static final String OWNER = "dev/unstablefarlands/items/ModItems";

    public static void main(String[] a) throws Exception {
        int patched = 0;
        try (ZipInputStream in = new ZipInputStream(new FileInputStream(a[0]));
             ZipOutputStream out = new ZipOutputStream(new FileOutputStream(a[1]))) {
            ZipEntry e;
            while ((e = in.getNextEntry()) != null) {
                byte[] b = in.readAllBytes();
                if (e.getName().equals(OWNER + ".class")) {
                    ClassNode cn = new ClassNode();
                    new ClassReader(b).accept(cn, 0);
                    for (MethodNode m : cn.methods) {
                        if (m.name.equals("register") && m.desc.equals("(Ljava/lang/String;Ljava/util/function/Function;)Lnet/minecraft/class_1792;")) {
                            m.instructions.clear();
                            m.tryCatchBlocks.clear();
                            m.localVariables = null;
                            m.instructions.add(new FieldInsnNode(Opcodes.GETSTATIC, "net/minecraft/class_1802", "field_8251", "Lnet/minecraft/class_1792;"));
                            m.instructions.add(new InsnNode(Opcodes.ARETURN));
                            m.maxStack = 1;
                            patched++;
                        } else if (m.name.equals("init") && m.desc.equals("()V")) {
                            m.instructions.clear();
                            m.tryCatchBlocks.clear();
                            m.localVariables = null;
                            m.instructions.add(new InsnNode(Opcodes.RETURN));
                            m.maxStack = 0;
                            patched++;
                        }
                    }
                    ClassWriter cw = new ClassWriter(0);
                    cn.accept(cw);
                    b = cw.toByteArray();
                }
                ZipEntry o = new ZipEntry(e.getName());
                out.putNextEntry(o);
                out.write(b);
                out.closeEntry();
            }
        }
        if (patched != 2) throw new IllegalStateException("UnstableStory ModItems not as expected (patched " + patched + "/2)");
        System.out.println("Patched UnstableStory: serpentbound_compass -> vanilla compass");
    }
}
