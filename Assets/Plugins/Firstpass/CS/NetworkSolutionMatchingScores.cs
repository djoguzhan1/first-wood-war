using System.Collections.Generic;
using MEService;
using UnityEngine;

public class NetworkSolutionMatchingScores : MonoBehaviourExt
{
	public UITable table;

	public NetworkSolutionMatchingScoreItem bestPlayer;

	public NetworkSolutionMatchingScoreItem myPlayer;

	public void OnShow()
	{
		User.Scores scores = Service.user.scores;
		List<User.Score> list = scores.GetList();
		User.Score bestScore = scores.GetBestScore();
		bestPlayer.SetName(bestScore.name);
		GameObject original = Resources.Load("Prefabs/UI/Windows/MultiplayerScoresItem") as GameObject;
		GameObject gameObject = null;
		NetworkSolutionMatchingScoreItem networkSolutionMatchingScoreItem = null;
		Transform[] componentsInChildren = table.transform.GetComponentsInChildren<Transform>(includeInactive: true);
		Transform[] array = componentsInChildren;
		foreach (Transform transform in array)
		{
			if (transform.parent == table.transform)
			{
				Object.Destroy(transform.gameObject);
			}
		}
		bestScore = scores.GetMyScore();
		uint num = bestScore.number;
		uint num2 = 0u;
		foreach (User.Score item in list)
		{
			num2++;
			gameObject = Object.Instantiate(original) as GameObject;
			gameObject.transform.parent = table.transform;
			gameObject.transform.localPosition = Vector3.zero;
			gameObject.transform.localScale = Vector3.one;
			networkSolutionMatchingScoreItem = gameObject.GetComponent<NetworkSolutionMatchingScoreItem>();
			networkSolutionMatchingScoreItem.SetName(num2 + ". " + item.name);
			networkSolutionMatchingScoreItem.SetScore(item.value);
			if (item.name == bestScore.name)
			{
				num = num2;
			}
		}
		if (bestScore.value == 0)
		{
			myPlayer.SetName(bestScore.name);
			myPlayer.SetScore(bestScore.value);
		}
		else
		{
			myPlayer.SetName(num + ". " + bestScore.name);
			myPlayer.SetScore(bestScore.value);
		}
		table.Reposition();
	}
}
