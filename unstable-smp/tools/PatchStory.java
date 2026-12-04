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
 *
 * Bigger armies (so the numbers can be raised in config/unstablesmp.json):
 *   StoryCast.cap(group)          -> result goes through dev.unstablesmp.Army.cap
 *   StoryCast.spawnCrowd / reinforce -> soldier count goes through dev.unstablesmp.Army.crowd
 * Nothing else in the story changes.
 *
 * Usage: java PatchStory in.jar out.jar
 */
public class PatchStory {
    static final String OWNER = "dev/unstablefarlands/items/ModItems";

    static final String CAST = "dev/unstablefarlands/story/StoryCast";
    static final String SIDE = "Ldev/unstablefarlands/story/script/Script$Side;";

    static int army(ClassNode cn) {
        int n = 0;
        for (MethodNode m : cn.methods) {
            if (m.name.equals("cap") && m.desc.equals("(Ljava/lang/String;)I")) {
                for (AbstractInsnNode i : m.instructions.toArray()) {
                    if (i.getOpcode() == Opcodes.IRETURN) {
                        m.instructions.insertBefore(i, new MethodInsnNode(Opcodes.INVOKESTATIC, "dev/unstablesmp/Army", "cap", "(I)I", false));
                    }
                }
                n++;
            } else if (m.name.equals("spawnCrowd") || m.name.equals("reinforce")) {
                // the soldier count is the first int argument, the side the first Script.Side argument
                Type[] args = Type.getArgumentTypes(m.desc);
                int slot = (m.access & Opcodes.ACC_STATIC) != 0 ? 0 : 1, count = -1, side = -1;
                for (Type t : args) {
                    if (count < 0 && t.getSort() == Type.INT) count = slot;
                    if (side < 0 && t.getDescriptor().equals(SIDE)) side = slot;
                    slot += t.getSize();
                }
                if (count < 0 || side < 0) continue;
                InsnList pre = new InsnList();
                pre.add(new VarInsnNode(Opcodes.ILOAD, count));
                pre.add(new VarInsnNode(Opcodes.ALOAD, side));
                pre.add(new MethodInsnNode(Opcodes.INVOKESTATIC, "dev/unstablesmp/Army", "crowd", "(ILjava/lang/Object;)I", false));
                pre.add(new VarInsnNode(Opcodes.ISTORE, count));
                m.instructions.insert(pre);
                m.maxStack = Math.max(m.maxStack, 2);
                n++;
            }
        }
        return n;
    }

    public static void main(String[] a) throws Exception {
        int patched = 0, armies = 0;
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
                if (e.getName().equals(CAST + ".class")) {
                    ClassNode cn = new ClassNode();
                    new ClassReader(b).accept(cn, 0);
                    armies = army(cn);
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
        if (armies < 3) throw new IllegalStateException("UnstableStory StoryCast not as expected (army hooks " + armies + "/3)");
        System.out.println("Patched UnstableStory: serpentbound_compass -> vanilla compass; army size hooks (" + armies + ")");
    }
}
