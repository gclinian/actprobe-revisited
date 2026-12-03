# Third-party notices

Our own code in this repository is released under the MIT License (`LICENSE`). The files listed below derive from
third-party projects and stay under the licenses of those projects. Projects that the code only imports or calls
(for example LIBERO, LeRobot, robosuite, MuJoCo, the policy checkpoints) are not redistributed here and are not
listed; install or download them from their own sources.

## ActProbe — Apache License 2.0

Full license text: `LICENSES/Apache-2.0.txt`.

Source: https://github.com/air-embodied-brain/actprobe, commit `bcdd52d201527100e0c337addfbc7d8be4a38e38`.
Paper: "ActProbe: Action-Space Probe for Early Failure Detection of Generative Robot Policies", arXiv:2606.08508.

- `wam/` is an overlay for that commit. It contains only files that we added; no ActProbe file is redistributed.
  `wam/README_WAM.md` is the section that we had prepended to ActProbe's `README.md`.
- These files contain portions adapted from ActProbe's `scripts/reproduce_table1.py`, `scripts/_table1_core.py` and
  `benchmarks/pi0_libero/code/eval/eval_alpha_sweep.py` (data loading and partition construction, dataset tensors,
  the training recipe, a list of constants). They were modified by us; their docstrings describe the changes.
  - `audit/scripts/audit_train.py`
  - `audit/scripts/cv_common.py`
  - `audit/scripts/cv_train.py`
  - `audit/scripts/cv_alarms.py`
  - `audit/scripts/expB_train.py`
  - `audit/scripts/rl_train.py`
  - `audit/scripts/ownaudit_train.py`
  - `audit/scripts/q58_actprobe_train.py`
  - `audit/scripts/q59_actprobe_train.py`

Other scripts import ActProbe's modules from a separate checkout at run time and do not contain its code.

## SAFE — MIT License

Source: https://github.com/vla-safe/SAFE, commit `b8e31df`. Paper: arXiv:2506.09937.
Copyright (c) 2026 SAFE contributors

- `audit/src/safe_patched/conf.py` — patched copy of `failure_prob/conf/__init__.py`
- `audit/src/safe_patched/train.py` — patched copy of `failure_prob/train.py`

Our changes are marked `# PATCH(actprobe)` in the files.

## LIBERO-CF (VLA-CF) — MIT License

Source: https://github.com/yuffish/VLA-CF, commit `8280a500a01f7f7d45efe202cb416ca362aa8c1a`.
Copyright (c) 2026 LIBERO-CF

- `audit/src/cf_task_map.json` — task file names, instructions and goal predicates derived from the LIBERO-CF task
  definitions.

## Light-WAM — MIT License

Source: https://github.com/L1ziang/Light-WAM, commit `db7d05e`.
Copyright (c) 2026 The FastWAM Authors
Copyright (c) 2026 The Light-WAM Authors

- `wam/wm_lw/rollout_lightwam.py` — wraps the official evaluation functions; a few lines are adapted from
  `experiments/libero/eval_libero_single.py`.
- `wam/scripts/wm_lw_requirements.txt` — the pip section of `scripts/libero_env.full.yml`, with the changes listed in
  the file header.

## Unified Video Action Model (UVA) — MIT License

Source: https://github.com/ShuangLI59/unified_video_action, commit `fe3dec8`.
Copyright (c) 2023 Columbia Artificial Intelligence and Robotics Lab

- `wam/wm_uva/rollout_uva.py` — wraps the official evaluation code; a few lines are adapted from
  `unified_video_action/env_runner/libero_image_runner.py`.
- `wam/scripts/wm_uva_requirements.txt` — version pins taken from the project's `conda_environment.yml`.

## Cosmos Policy — Apache License 2.0

Source: https://github.com/NVlabs/cosmos-policy, commit `18a2acc`.
Copyright (c) 2025 NVIDIA CORPORATION & AFFILIATES

- `wam/third_party_patches/cosmos_policy/0001-no-eager-gated-base-ckpt-download.patch`
- `wam/third_party_patches/cosmos_policy/0002-vae-path-env-override.patch`

The patches contain context lines of the original files and our changes (marked `[wm_cp patch]`).

## Not third-party

`audit/src/vlafd/`, `audit/src/paraphrases_v2.json` and `audit/scripts/expB_sibling_features.py` were copied from an
earlier project of the same authors (`audit/src/vlafd/COPIED_FROM.txt`). They are covered by `LICENSE`.

---

## MIT License (text; applies to the MIT-licensed files above with the copyright lines given there)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

---

## Apache License 2.0 (text; applies to the Apache-licensed portions above)

```

                                 Apache License
                           Version 2.0, January 2004
                        http://www.apache.org/licenses/

   TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

   1. Definitions.

      "License" shall mean the terms and conditions for use, reproduction,
      and distribution as defined by Sections 1 through 9 of this document.

      "Licensor" shall mean the copyright owner or entity authorized by
      the copyright owner that is granting the License.

      "Legal Entity" shall mean the union of the acting entity and all
      other entities that control, are controlled by, or are under common
      control with that entity. For the purposes of this definition,
      "control" means (i) the power, direct or indirect, to cause the
      direction or management of such entity, whether by contract or
      otherwise, or (ii) ownership of fifty percent (50%) or more of the
      outstanding shares, or (iii) beneficial ownership of such entity.

      "You" (or "Your") shall mean an individual or Legal Entity
      exercising permissions granted by this License.

      "Source" form shall mean the preferred form for making modifications,
      including but not limited to software source code, documentation
      source, and configuration files.

      "Object" form shall mean any form resulting from mechanical
      transformation or translation of a Source form, including but
      not limited to compiled object code, generated documentation,
      and conversions to other media types.

      "Work" shall mean the work of authorship, whether in Source or
      Object form, made available under the License, as indicated by a
      copyright notice that is included in or attached to the work
      (an example is provided in the Appendix below).

      "Derivative Works" shall mean any work, whether in Source or Object
      form, that is based on (or derived from) the Work and for which the
      editorial revisions, annotations, elaborations, or other modifications
      represent, as a whole, an original work of authorship. For the purposes
      of this License, Derivative Works shall not include works that remain
      separable from, or merely link (or bind by name) to the interfaces of,
      the Work and Derivative Works thereof.

      "Contribution" shall mean any work of authorship, including
      the original version of the Work and any modifications or additions
      to that Work or Derivative Works thereof, that is intentionally
      submitted to Licensor for inclusion in the Work by the copyright owner
      or by an individual or Legal Entity authorized to submit on behalf of
      the copyright owner. For the purposes of this definition, "submitted"
      means any form of electronic, verbal, or written communication sent
      to the Licensor or its representatives, including but not limited to
      communication on electronic mailing lists, source code control systems,
      and issue tracking systems that are managed by, or on behalf of, the
      Licensor for the purpose of discussing and improving the Work, but
      excluding communication that is conspicuously marked or otherwise
      designated in writing by the copyright owner as "Not a Contribution."

      "Contributor" shall mean Licensor and any individual or Legal Entity
      on behalf of whom a Contribution has been received by Licensor and
      subsequently incorporated within the Work.

   2. Grant of Copyright License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      copyright license to reproduce, prepare Derivative Works of,
      publicly display, publicly perform, sublicense, and distribute the
      Work and such Derivative Works in Source or Object form.

   3. Grant of Patent License. Subject to the terms and conditions of
      this License, each Contributor hereby grants to You a perpetual,
      worldwide, non-exclusive, no-charge, royalty-free, irrevocable
      (except as stated in this section) patent license to make, have made,
      use, offer to sell, sell, import, and otherwise transfer the Work,
      where such license applies only to those patent claims licensable
      by such Contributor that are necessarily infringed by their
      Contribution(s) alone or by combination of their Contribution(s)
      with the Work to which such Contribution(s) was submitted. If You
      institute patent litigation against any entity (including a
      cross-claim or counterclaim in a lawsuit) alleging that the Work
      or a Contribution incorporated within the Work constitutes direct
      or contributory patent infringement, then any patent licenses
      granted to You under this License for that Work shall terminate
      as of the date such litigation is filed.

   4. Redistribution. You may reproduce and distribute copies of the
      Work or Derivative Works thereof in any medium, with or without
      modifications, and in Source or Object form, provided that You
      meet the following conditions:

      (a) You must give any other recipients of the Work or
          Derivative Works a copy of this License; and

      (b) You must cause any modified files to carry prominent notices
          stating that You changed the files; and

      (c) You must retain, in the Source form of any Derivative Works
          that You distribute, all copyright, patent, trademark, and
          attribution notices from the Source form of the Work,
          excluding those notices that do not pertain to any part of
          the Derivative Works; and

      (d) If the Work includes a "NOTICE" text file as part of its
          distribution, then any Derivative Works that You distribute must
          include a readable copy of the attribution notices contained
          within such NOTICE file, excluding those notices that do not
          pertain to any part of the Derivative Works, in at least one
          of the following places: within a NOTICE text file distributed
          as part of the Derivative Works; within the Source form or
          documentation, if provided along with the Derivative Works; or,
          within a display generated by the Derivative Works, if and
          wherever such third-party notices normally appear. The contents
          of the NOTICE file are for informational purposes only and
          do not modify the License. You may add Your own attribution
          notices within Derivative Works that You distribute, alongside
          or as an addendum to the NOTICE text from the Work, provided
          that such additional attribution notices cannot be construed
          as modifying the License.

      You may add Your own copyright statement to Your modifications and
      may provide additional or different license terms and conditions
      for use, reproduction, or distribution of Your modifications, or
      for any such Derivative Works as a whole, provided Your use,
      reproduction, and distribution of the Work otherwise complies with
      the conditions stated in this License.

   5. Submission of Contributions. Unless You explicitly state otherwise,
      any Contribution intentionally submitted for inclusion in the Work
      by You to the Licensor shall be under the terms and conditions of
      this License, without any additional terms or conditions.
      Notwithstanding the above, nothing herein shall supersede or modify
      the terms of any separate license agreement you may have executed
      with Licensor regarding such Contributions.

   6. Trademarks. This License does not grant permission to use the trade
      names, trademarks, service marks, or product names of the Licensor,
      except as required for reasonable and customary use in describing the
      origin of the Work and reproducing the content of the NOTICE file.

   7. Disclaimer of Warranty. Unless required by applicable law or
      agreed to in writing, Licensor provides the Work (and each
      Contributor provides its Contributions) on an "AS IS" BASIS,
      WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or
      implied, including, without limitation, any warranties or conditions
      of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A
      PARTICULAR PURPOSE. You are solely responsible for determining the
      appropriateness of using or redistributing the Work and assume any
      risks associated with Your exercise of permissions under this License.

   8. Limitation of Liability. In no event and under no legal theory,
      whether in tort (including negligence), contract, or otherwise,
      unless required by applicable law (such as deliberate and grossly
      negligent acts) or agreed to in writing, shall any Contributor be
      liable to You for damages, including any direct, indirect, special,
      incidental, or consequential damages of any character arising as a
      result of this License or out of the use or inability to use the
      Work (including but not limited to damages for loss of goodwill,
      work stoppage, computer failure or malfunction, or any and all
      other commercial damages or losses), even if such Contributor
      has been advised of the possibility of such damages.

   9. Accepting Warranty or Additional Liability. While redistributing
      the Work or Derivative Works thereof, You may choose to offer,
      and charge a fee for, acceptance of support, warranty, indemnity,
      or other liability obligations and/or rights consistent with this
      License. However, in accepting such obligations, You may act only
      on Your own behalf and on Your sole responsibility, not on behalf
      of any other Contributor, and only if You agree to indemnify,
      defend, and hold each Contributor harmless for any liability
      incurred by, or claims asserted against, such Contributor by reason
      of your accepting any such warranty or additional liability.

   END OF TERMS AND CONDITIONS

   APPENDIX: How to apply the Apache License to your work.

      To apply the Apache License to your work, attach the following
      boilerplate notice, with the fields enclosed by brackets "[]"
      replaced with your own identifying information. (Don't include
      the brackets!)  The text should be enclosed in the appropriate
      comment syntax for the file format. We also recommend that a
      file or class name and description of purpose be included on the
      same "printed page" as the copyright notice for easier
      identification within third-party archives.

   Copyright [yyyy] [name of copyright owner]

   Licensed under the Apache License, Version 2.0 (the "License");
   you may not use this file except in compliance with the License.
   You may obtain a copy of the License at

       http://www.apache.org/licenses/LICENSE-2.0

   Unless required by applicable law or agreed to in writing, software
   distributed under the License is distributed on an "AS IS" BASIS,
   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   See the License for the specific language governing permissions and
   limitations under the License.
```
