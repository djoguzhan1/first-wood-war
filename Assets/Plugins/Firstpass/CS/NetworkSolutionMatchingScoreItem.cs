using UnityEngine;

public class NetworkSolutionMatchingScoreItem : MonoBehaviour
{
	public UILabel username;

	public UILabel score;

	public void SetName(string username)
	{
		this.username.text = username;
	}

	public void SetScore(uint score)
	{
		this.score.text = score.ToString();
	}
}
