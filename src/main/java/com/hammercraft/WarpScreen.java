package com.hammercraft;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;

public class WarpScreen extends Screen {
    private final BlockPos pos;

    private WarpScreen(BlockPos pos) {
        super(Component.translatable("screen.hammercraft.warp"));
        this.pos = pos;
    }

    public static void open(BlockPos pos) { Minecraft.getInstance().setScreen(new WarpScreen(pos)); }

    @Override
    protected void init() {
        int y = height / 2 - Planet.values().length * 12;
        for (Planet planet : Planet.values()) {
            Button button = Button.builder(planet.title(), b -> {
                Network.CHANNEL.sendToServer(new Network.Jump(pos, planet.ordinal()));
                onClose();
            }).bounds(width / 2 - 100, y, 200, 20).build();
            button.active = minecraft.level.dimension() != planet.key;
            addRenderableWidget(button);
            y += 24;
        }
    }

    @Override
    public void render(GuiGraphics graphics, int mouseX, int mouseY, float partialTick) {
        renderBackground(graphics);
        graphics.drawCenteredString(font, title, width / 2, height / 2 - 80, 0xD4AF37);
        super.render(graphics, mouseX, mouseY, partialTick);
    }

    @Override
    public boolean isPauseScreen() { return false; }
}
