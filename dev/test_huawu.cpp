#include "../src/HuawuI18NCore.hpp"
#include "imgui.h"
#include "imgui_internal.h"
#include <cassert>
#include <cstdio>
#include <string>

using namespace huawu_i18n;
static std::string tr(const char* begin, const char* end = nullptr) {
    const auto v = translate(begin,end);
    return std::string(v.data, v.size);
}
int main() {
    assert(translate(nullptr).size == 0);
    assert(tr("").empty());
    assert(tr("Known scripts:") == "已识别的脚本：");
    assert(tr("PAK Directory Loading") == "PAK 目录加载");
    assert(tr("Configuration") == "设置");
    assert(tr("Author: praydog").find("01481") != std::string::npos);
    const char* recent = "Show recent##ShowRecentFaultyFiles";
    assert(tr(recent,recent+11) == "显示最近记录");
    assert(tr("##Hidden") == "##Hidden");
    assert(tr("Unlisted MOD text") == "Unlisted MOD text");
    assert(tr("Missing file") == "文件缺失");
    assert(tr("Should Be Encrypted") == "应加密");
    assert(tr("Unknown reason") == "未知原因");
    const char* input = "Font";
    { InputScope editing_scope(input); assert(tr(input) == "Font"); }
    assert(tr(input) == "字体");
    assert(compatible("%zu %.2f %% %s", "第 %zu 位 %.2f %% %s"));
    assert(!compatible("%s","%d"));
    assert(!compatible("%d","%d %s"));
    assert(!compatible("hello","%n"));
    assert(!compatible("%zu","%u"));
    char buf[256];
    std::snprintf(buf,sizeof(buf),huawu_i18n::format("Unique loose textures loaded: %zu"),std::size_t(139));
    assert(std::string(buf) == "已加载的松散纹理数（去重）：139");
    std::snprintf(buf,sizeof(buf),huawu_i18n::format("Last Script Error: %s"),"test.lua:100%");
    assert(std::string(buf) == "最近一次脚本错误：test.lua:100%");
    ImGui::CreateContext();
    auto& io = ImGui::GetIO();
    io.IniFilename = nullptr;
    io.DisplaySize = ImVec2(1920,1080);
    io.DeltaTime = 1.0f / 60;
    unsigned char* pixels;
    int width, height;
    io.Fonts->GetTexDataAsRGBA32(&pixels, &width, &height);
    for (int i=0; i<3; ++i) {
        ImGui::NewFrame();
        ImGui::SetNextWindowSize(ImVec2(680,600));
        ImGui::Begin("REF_TEST");
        assert(ImGui::CalcTextSize(recent,nullptr,true).x == ImGui::CalcTextSize("显示最近记录").x);
        ImGuiID intended = ImGui::GetID(recent);
        if (ImGui::TreeNode(recent)) ImGui::TreePop();
        assert(ImGui::GetItemID() == intended);
        bool state = false;
        ImGui::Checkbox("Enable Loose File Loader", &state);
        assert(ImGui::GetItemID() == ImGui::GetID("Enable Loose File Loader"));
        char data[] = "Font";
        ImGui::InputText("Method Name",data,sizeof(data));
        assert(!std::strcmp(data,"Font") && editing()==nullptr);
        ImGui::Text("Author: praydog");
        ImGui::TextWrapped("Commit hash: %s", "186a3435");
        ImGui::Text("Total Game Time: %.3fms", 12.3);
        ImGui::LabelText("Font","%s","DEFAULT");
        ImGui::BulletText("Error: %s","file.lua");
        if (ImGui::TreeNode("same-english-id","%s (%zu)",tr("Missing File").c_str(),std::size_t(45))) ImGui::TreePop();
        assert(ImGui::GetItemID() == ImGui::GetID("same-english-id"));
        if (ImGui::TreeNode(static_cast<const void*>(data), "Collision %d %d", 5, 3)) ImGui::TreePop();
        ImGui::End();
        ImGui::Render();
        if(i>0) assert(ImGui::GetDrawData()->TotalVtxCount > 0);
    }
    ImGui::DestroyContext();
    std::puts("Huawu display checks passed.");
}
