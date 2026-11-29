using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class InGameMenu : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024toMainMenu_00241531 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (NetworkSolutionView.onlineMode || NetworkSolutionView.skirmishMode)
					{
						if (NetworkSolutionView.skirmishMode)
						{
							Service.instance.updateWin(InstanceExtension.bot.id, Service.user.id, botwon: true, userwon: false, gameEnds: false);
						}
						else
						{
							Service.instance.updateWin(0u, Service.user.id, botwon: false, userwon: false, gameEnds: false);
						}
						NetworkSolutionView.onlineMode = false;
						NetworkSolutionView.skirmishMode = false;
						if (NetworkSolutionReference.multiplayerMode == MultiplayerMode.GameCenter)
						{
							Players.sendQuitState();
							Time.timeScale = 1f;
							result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
							break;
						}
					}
					goto IL_00c9;
				case 2:
					PlayerPrefsExt.SetInt("Multiplayer.defeat", PlayerPrefsExt.GetInt("Multiplayer.defeat", 0) + 1);
					goto IL_00c9;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00c9:
					App.playGame();
					App.openMainMenu();
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	private Window settingsWindow;

	public virtual IEnumerator toMainMenu()
	{
		return new _0024toMainMenu_00241531().GetEnumerator();
	}

	public virtual void restartLevel()
	{
		App.playGame();
		App.restartCurrentLevel();
	}

	public virtual void hideSettings()
	{
		if (settingsWindow != null)
		{
			settingsWindow.destroy();
		}
		App.playCamera();
	}

	public virtual void showSettings()
	{
		App.pauseCamera();
		settingsWindow = Windows.createWindow(Windows.Type.Settings, new object[0]);
		settingsWindow.lockBackground();
		settingsWindow.setBackgroundActive();
		settingsWindow.show();
		settingsWindow.OnHide = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(hideSettings));
	}

	public virtual void toggleSpeed()
	{
		App.toggleSpeed();
	}
}
